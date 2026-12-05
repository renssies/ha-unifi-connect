"""Client for the UniFi Connect controller API.

Talks to the UniFi Connect API exposed on a UniFi console:
- Authenticate with ``POST /api/auth`` and capture the CSRF token.
- List devices (with their ``shadow`` state) from
  ``/proxy/connect/api/v2/devices?shadow=true``.
- List playlists (media) from ``/proxy/connect/api/v2/playlists``.
- Issue commands by PATCHing ``/proxy/connect/api/v2/devices/{id}/status`` with
  the per-model action UUID (see ``ACTION_MAPS`` in const.py).
"""

from __future__ import annotations

from typing import Any

import aiohttp

from .const import LOGGER

_LOGIN_PATHS = (
    ("/api/auth/login", {"username": "{u}", "password": "{p}"}),
    ("/api/auth", {"username": "{u}", "password": "{p}"}),
)
_HTTP_UNAUTHORIZED = 401
_HTTP_FORBIDDEN = 403
# Keep these short: an unreachable console must not hold up Home Assistant's
# startup (the config entry retries setup in the background instead).
_TIMEOUT = aiohttp.ClientTimeout(total=15, sock_connect=5)


class UniFiConnectError(Exception):
    """Base error for the UniFi Connect API."""


class UniFiConnectAuthError(UniFiConnectError):
    """Raised when authentication with the controller fails."""


class UniFiConnectConnectionError(UniFiConnectError):
    """Raised when the controller cannot be reached or rejects a request."""


class UniFiConnectUnreachableError(UniFiConnectConnectionError):
    """Raised on transport failures: the controller did not answer at all."""


class UniFiConnectClient:
    """Minimal async client for a UniFi Connect controller."""

    def __init__(
        self,
        host: str,
        username: str,
        password: str,
        *,
        verify_ssl: bool = False,
    ) -> None:
        """Initialize the client."""
        self._base = f"https://{host}"
        self._username = username
        self._password = password
        self._ssl: bool | None = None if verify_ssl else False
        self._session: aiohttp.ClientSession | None = None
        self._csrf: str | None = None

    async def async_close(self) -> None:
        """Close the underlying HTTP session."""
        if self._session is not None:
            await self._session.close()
            self._session = None

    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self._csrf:
            headers["X-Csrf-Token"] = self._csrf
        return headers

    async def async_login(self) -> None:
        """Authenticate against the controller and capture the CSRF token."""
        if self._session is None:
            self._session = aiohttp.ClientSession(
                cookie_jar=aiohttp.CookieJar(unsafe=True), timeout=_TIMEOUT
            )

        last_error: Exception | None = None
        for path, template in _LOGIN_PATHS:
            payload = {
                key: value.format(u=self._username, p=self._password)
                for key, value in template.items()
            }
            try:
                async with self._session.post(
                    f"{self._base}{path}", json=payload, ssl=self._ssl
                ) as resp:
                    if resp.status in (_HTTP_UNAUTHORIZED, _HTTP_FORBIDDEN):
                        last_error = UniFiConnectAuthError("Invalid credentials")
                        continue
                    if resp.status >= 400:  # noqa: PLR2004
                        last_error = UniFiConnectConnectionError(
                            f"Login failed ({resp.status})"
                        )
                        continue
                    token = resp.headers.get("X-Csrf-Token")
                    if not token:
                        with_body = await _safe_json(resp)
                        token = (with_body or {}).get("csrfToken")
                    self._csrf = token
                    LOGGER.debug("UniFi Connect login OK via %s", path)
                    return
            except (aiohttp.ClientError, TimeoutError) as err:
                # Transport-level failure: the console itself is unreachable, so
                # trying the next login path would only wait for another timeout.
                raise UniFiConnectUnreachableError(
                    f"Cannot reach {self._base}: {err or type(err).__name__}"
                ) from err

        if isinstance(last_error, UniFiConnectError):
            raise last_error
        raise UniFiConnectConnectionError("All login attempts failed")

    async def _request(
        self, method: str, path: str, *, json: Any | None = None, _retry: bool = True
    ) -> Any:
        """Perform an authenticated request, re-logging in once on 401/403."""
        if self._session is None:
            await self.async_login()
        assert self._session is not None  # noqa: S101

        try:
            async with self._session.request(
                method,
                f"{self._base}{path}",
                json=json,
                headers=self._headers(),
                ssl=self._ssl,
            ) as resp:
                if resp.status in (_HTTP_UNAUTHORIZED, _HTTP_FORBIDDEN) and _retry:
                    LOGGER.debug("UniFi Connect %s %s -> re-auth", method, path)
                    await self.async_login()
                    return await self._request(method, path, json=json, _retry=False)
                if resp.status in (_HTTP_UNAUTHORIZED, _HTTP_FORBIDDEN):
                    raise UniFiConnectAuthError(f"Unauthorized ({resp.status})")
                if resp.status >= 400:  # noqa: PLR2004
                    body = await resp.text()
                    raise UniFiConnectConnectionError(
                        f"{method} {path} failed ({resp.status}): {body[:200]}"
                    )
                return await _safe_json(resp)
        except (aiohttp.ClientError, TimeoutError) as err:
            raise UniFiConnectUnreachableError(
                f"{method} {path} failed: {err or type(err).__name__}"
            ) from err

    async def async_get_devices(self) -> list[dict[str, Any]]:
        """Return all Connect devices with their shadow state."""
        body = await self._request(
            "GET", "/proxy/connect/api/v2/devices?shadow=true"
        )
        if isinstance(body, dict) and isinstance(body.get("data"), list):
            return body["data"]
        if isinstance(body, list):
            return body
        return []

    async def async_get_playlists(self) -> list[dict[str, Any]]:
        """Return the Connect server's playlists / media."""
        return await self._get_collection("/proxy/connect/api/v2/playlists")

    async def async_get_layouts(self) -> list[dict[str, Any]]:
        """Return the Connect server's layouts."""
        return await self._get_collection("/proxy/connect/api/v2/layouts")

    async def async_get_folders(self) -> list[dict[str, Any]]:
        """Return the Connect server's content folders."""
        return await self._get_collection("/proxy/connect/api/v2/folders")

    async def _get_collection(self, path: str) -> list[dict[str, Any]]:
        """GET a Connect collection endpoint and return its ``data`` list."""
        body = await self._request("GET", path)
        if isinstance(body, dict) and isinstance(body.get("data"), list):
            return body["data"]
        if isinstance(body, list):
            return body
        return []

    async def async_perform_action(
        self,
        device_id: str,
        action_id: str,
        action_name: str,
        args: dict[str, Any] | None = None,
    ) -> Any:
        """Run a Connect action on a device by PATCHing its status endpoint."""
        payload = {"id": action_id, "name": action_name, "args": args or {}}
        LOGGER.debug("UniFi Connect action %s on %s: %s", action_name, device_id, args)
        return await self._request(
            "PATCH",
            f"/proxy/connect/api/v2/devices/{device_id}/status",
            json=payload,
        )


async def _safe_json(resp: aiohttp.ClientResponse) -> Any:
    """Return parsed JSON, or None if the body is empty/not JSON."""
    try:
        return await resp.json(content_type=None)
    except (aiohttp.ContentTypeError, ValueError):
        return None

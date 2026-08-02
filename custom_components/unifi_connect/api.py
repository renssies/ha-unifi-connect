"""Thin API client for the UniFi Connect / DisplayCast Pro controller.

This is a scaffold. The real client should talk to the UniFi Connect controller
API and expose the DisplayCast Pro devices and their controls. All network
access lives here so the coordinator and entities stay transport-agnostic.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from aiohttp import ClientSession

from .const import LOGGER


class UniFiConnectError(Exception):
    """Base error for the UniFi Connect API."""


class UniFiConnectAuthError(UniFiConnectError):
    """Raised when authentication with the controller fails."""


class UniFiConnectConnectionError(UniFiConnectError):
    """Raised when the controller cannot be reached."""


@dataclass
class DisplayCastDevice:
    """Represents a single UniFi DisplayCast Pro device."""

    device_id: str
    name: str
    online: bool = False
    raw: dict[str, Any] = field(default_factory=dict)


class UniFiConnectClient:
    """Minimal async client for the UniFi Connect controller."""

    def __init__(  # noqa: PLR0913
        self,
        session: ClientSession,
        host: str,
        port: int,
        username: str,
        password: str,
        *,
        verify_ssl: bool = False,
    ) -> None:
        """Initialize the client."""
        self._session = session
        self._host = host
        self._port = port
        self._username = username
        self._password = password
        self._verify_ssl = verify_ssl

    @property
    def base_url(self) -> str:
        """Return the base URL of the controller."""
        return f"https://{self._host}:{self._port}"

    async def async_login(self) -> None:
        """Authenticate against the controller.

        TODO: Implement the real login handshake. Raise UniFiConnectAuthError on
        bad credentials and UniFiConnectConnectionError on transport failures.
        """
        LOGGER.debug("async_login (stub) against %s", self.base_url)

    async def async_get_devices(self) -> list[DisplayCastDevice]:
        """Return the list of DisplayCast Pro devices.

        TODO: Query the controller. For now returns a single fake device so the
        media_player platform has something to render during development.
        """
        LOGGER.debug("async_get_devices (stub)")
        return [
            DisplayCastDevice(
                device_id="displaycast-pro-demo",
                name="DisplayCast Pro (demo)",
                online=True,
            )
        ]

    async def async_send_command(self, device_id: str, command: str) -> None:
        """Send a control command to a DisplayCast Pro device.

        TODO: Implement real command dispatch (play/pause/source/etc.).
        """
        LOGGER.debug("async_send_command (stub): %s -> %s", device_id, command)

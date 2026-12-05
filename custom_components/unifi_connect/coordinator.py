"""DataUpdateCoordinator for UniFi Connect."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

try:  # Home Assistant 2026.12+: logged at info level instead of error.
    from homeassistant.helpers.update_coordinator import UpdateFailedUnreachable
except ImportError:  # pragma: no cover - older Home Assistant
    UpdateFailedUnreachable = UpdateFailed

from .api import (
    UniFiConnectAuthError,
    UniFiConnectClient,
    UniFiConnectError,
    UniFiConnectUnreachableError,
)
from .const import DOMAIN, LOGGER, UPDATE_INTERVAL


class UniFiConnectCoordinator(DataUpdateCoordinator[dict[str, dict[str, Any]]]):
    """Polls the controller and keeps device + playlist state up to date."""

    def __init__(
        self, hass: HomeAssistant, entry: ConfigEntry, client: UniFiConnectClient
    ) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=UPDATE_INTERVAL,
        )
        self.client = client
        self.playlists: list[dict[str, Any]] = []
        self.layouts: list[dict[str, Any]] = []
        self.folders: dict[str, str] = {}

    async def _async_update_data(self) -> dict[str, dict[str, Any]]:
        """Fetch devices (keyed by id) and refresh the playlist list."""
        try:
            devices = await self.client.async_get_devices()
        except UniFiConnectAuthError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except UniFiConnectUnreachableError as err:
            raise UpdateFailedUnreachable(str(err)) from err
        except UniFiConnectError as err:
            raise UpdateFailed(str(err)) from err

        # Content lists are secondary; keep the last values if a call fails.
        try:
            self.playlists = await self.client.async_get_playlists()
            self.layouts = await self.client.async_get_layouts()
            folders = await self.client.async_get_folders()
            self.folders = {
                folder["id"]: folder.get("name", "")
                for folder in folders
                if folder.get("id")
            }
        except UniFiConnectError as err:
            LOGGER.debug("Failed to refresh Connect content: %s", err)

        return {device["id"]: device for device in devices if device.get("id")}

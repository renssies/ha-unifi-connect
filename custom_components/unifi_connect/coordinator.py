"""DataUpdateCoordinator for UniFi Connect."""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import (
    UniFiConnectAuthError,
    UniFiConnectClient,
    UniFiConnectError,
)
from .const import DOMAIN, LOGGER, UPDATE_INTERVAL


class UniFiConnectCoordinator(DataUpdateCoordinator[dict[str, dict[str, Any]]]):
    """Polls the controller and keeps device + playlist state up to date."""

    def __init__(self, hass: HomeAssistant, client: UniFiConnectClient) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            LOGGER,
            name=DOMAIN,
            update_interval=UPDATE_INTERVAL,
        )
        self.client = client
        self.playlists: list[dict[str, Any]] = []

    async def _async_update_data(self) -> dict[str, dict[str, Any]]:
        """Fetch devices (keyed by id) and refresh the playlist list."""
        try:
            devices = await self.client.async_get_devices()
        except UniFiConnectAuthError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except UniFiConnectError as err:
            raise UpdateFailed(str(err)) from err

        # Playlists are secondary; keep the last list if this call fails.
        try:
            self.playlists = await self.client.async_get_playlists()
        except UniFiConnectError as err:
            LOGGER.debug("Failed to refresh playlists: %s", err)

        return {device["id"]: device for device in devices if device.get("id")}

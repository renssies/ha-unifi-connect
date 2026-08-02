"""DataUpdateCoordinator for UniFi Connect (DisplayCast Pro)."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import DisplayCastDevice, UniFiConnectClient, UniFiConnectError
from .const import DOMAIN, LOGGER, UPDATE_INTERVAL


class UniFiConnectCoordinator(DataUpdateCoordinator[dict[str, DisplayCastDevice]]):
    """Polls the controller and keeps DisplayCast Pro device state up to date."""

    def __init__(self, hass: HomeAssistant, client: UniFiConnectClient) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            LOGGER,
            name=DOMAIN,
            update_interval=UPDATE_INTERVAL,
        )
        self.client = client

    async def _async_update_data(self) -> dict[str, DisplayCastDevice]:
        """Fetch the latest device data from the controller."""
        try:
            devices = await self.client.async_get_devices()
        except UniFiConnectError as err:
            raise UpdateFailed(str(err)) from err
        return {device.device_id: device for device in devices}

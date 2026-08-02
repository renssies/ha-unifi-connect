"""Media player platform for UniFi DisplayCast Pro devices."""

from __future__ import annotations

from homeassistant.components.media_player import (
    MediaPlayerEntity,
    MediaPlayerEntityFeature,
    MediaPlayerState,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import UniFiConnectConfigEntry
from .api import DisplayCastDevice
from .const import DOMAIN
from .coordinator import UniFiConnectCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: UniFiConnectConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up DisplayCast Pro media players from a config entry."""
    coordinator = entry.runtime_data
    async_add_entities(
        DisplayCastMediaPlayer(coordinator, device_id)
        for device_id in coordinator.data
    )


class DisplayCastMediaPlayer(
    CoordinatorEntity[UniFiConnectCoordinator], MediaPlayerEntity
):
    """Represents a single UniFi DisplayCast Pro device as a media player."""

    _attr_has_entity_name = True
    _attr_name = None
    _attr_supported_features = (
        MediaPlayerEntityFeature.PLAY
        | MediaPlayerEntityFeature.PAUSE
        | MediaPlayerEntityFeature.STOP
    )

    def __init__(
        self, coordinator: UniFiConnectCoordinator, device_id: str
    ) -> None:
        """Initialize the media player."""
        super().__init__(coordinator)
        self._device_id = device_id
        self._attr_unique_id = device_id
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, device_id)},
            name=self._device.name,
            manufacturer="Ubiquiti",
            model="DisplayCast Pro",
        )

    @property
    def _device(self) -> DisplayCastDevice:
        """Return the backing device from the coordinator."""
        return self.coordinator.data[self._device_id]

    @property
    def available(self) -> bool:
        """Return True if the device is online."""
        return super().available and self._device.online

    @property
    def state(self) -> MediaPlayerState:
        """Return the current playback state."""
        # TODO: Derive real state from device data.
        return MediaPlayerState.IDLE

    async def async_media_play(self) -> None:
        """Send a play command."""
        await self.coordinator.client.async_send_command(self._device_id, "play")

    async def async_media_pause(self) -> None:
        """Send a pause command."""
        await self.coordinator.client.async_send_command(self._device_id, "pause")

    async def async_media_stop(self) -> None:
        """Send a stop command."""
        await self.coordinator.client.async_send_command(self._device_id, "stop")

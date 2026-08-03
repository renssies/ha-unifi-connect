"""Number platform for UniFi Connect (volume)."""

from __future__ import annotations

from typing import Any

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import UniFiConnectConfigEntry
from .const import ACTION_MAPS, DEFAULT_MAX_VOLUME
from .entity import UniFiConnectEntity, device_model


async def async_setup_entry(
    hass: HomeAssistant,
    entry: UniFiConnectConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up UniFi Connect number entities for supported devices."""
    coordinator = entry.runtime_data
    entities: list[NumberEntity] = [
        UniFiConnectVolumeNumber(coordinator, device)
        for device in coordinator.data.values()
        if "volume" in ACTION_MAPS.get(device_model(device), {})
    ]
    async_add_entities(entities)


class UniFiConnectVolumeNumber(UniFiConnectEntity, NumberEntity):
    """Volume slider for the display."""

    _attr_translation_key = "volume"
    _attr_name = "Volume"
    _attr_icon = "mdi:volume-high"
    _attr_mode = NumberMode.SLIDER
    _attr_native_min_value = 0
    _attr_native_step = 1

    def __init__(self, coordinator: Any, device: dict[str, Any]) -> None:
        """Initialize the volume number."""
        super().__init__(coordinator, device)
        self._attr_unique_id = f"{self._device_id}-volume"

    @property
    def native_max_value(self) -> float:
        """Return the device's maximum volume (from its features)."""
        device = self.device or {}
        volume = (device.get("features") or {}).get("volume") or {}
        return float(volume.get("max", DEFAULT_MAX_VOLUME))

    @property
    def native_value(self) -> float | None:
        """Return the current volume."""
        volume = self.shadow.get("volume")
        return float(volume) if volume is not None else None

    async def async_set_native_value(self, value: float) -> None:
        """Set the volume."""
        await self._async_action("volume", {"value": int(value)})

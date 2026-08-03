"""Switch platform for UniFi Connect (power, web auto-reload)."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import UniFiConnectConfigEntry
from .const import ACTION_MAPS
from .entity import UniFiConnectEntity, device_model


async def async_setup_entry(
    hass: HomeAssistant,
    entry: UniFiConnectConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up UniFi Connect switches for supported devices."""
    coordinator = entry.runtime_data
    entities: list[SwitchEntity] = []
    for device in coordinator.data.values():
        actions = ACTION_MAPS.get(device_model(device), {})
        if "display_on" in actions and "display_off" in actions:
            entities.append(UniFiConnectPowerSwitch(coordinator, device))
        if "enable_auto_reload" in actions and "disable_auto_reload" in actions:
            entities.append(UniFiConnectAutoReloadSwitch(coordinator, device))
    async_add_entities(entities)


class UniFiConnectPowerSwitch(UniFiConnectEntity, SwitchEntity):
    """Turns the display on/off."""

    _attr_translation_key = "power"
    _attr_name = "Power"

    def __init__(self, coordinator: Any, device: dict[str, Any]) -> None:
        """Initialize the power switch."""
        super().__init__(coordinator, device)
        self._attr_unique_id = f"{self._device_id}-power"

    @property
    def is_on(self) -> bool | None:
        """Return whether the display is on."""
        return self.shadow.get("display")

    async def async_turn_on(self, **_kwargs: Any) -> None:
        """Turn the display on."""
        await self._async_action("display_on")

    async def async_turn_off(self, **_kwargs: Any) -> None:
        """Turn the display off."""
        await self._async_action("display_off")


class UniFiConnectAutoReloadSwitch(UniFiConnectEntity, SwitchEntity):
    """Toggles automatic reloading of the web page (web mode)."""

    _attr_translation_key = "auto_reload"
    _attr_name = "Auto reload"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator: Any, device: dict[str, Any]) -> None:
        """Initialize the auto-reload switch."""
        super().__init__(coordinator, device)
        self._attr_unique_id = f"{self._device_id}-auto-reload"

    @property
    def is_on(self) -> bool | None:
        """Return whether web auto-reload is enabled."""
        return self.shadow.get("autoReload")

    async def async_turn_on(self, **_kwargs: Any) -> None:
        """Enable web auto-reload."""
        await self._async_action("enable_auto_reload")

    async def async_turn_off(self, **_kwargs: Any) -> None:
        """Disable web auto-reload."""
        await self._async_action("disable_auto_reload")

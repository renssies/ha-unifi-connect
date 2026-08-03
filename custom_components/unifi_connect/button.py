"""Button platform for UniFi Connect (reload page, restart)."""

from __future__ import annotations

from typing import Any

from homeassistant.components.button import ButtonDeviceClass, ButtonEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import UniFiConnectConfigEntry
from .const import ACTION_MAPS
from .entity import UniFiConnectEntity, device_model


async def async_setup_entry(
    hass: HomeAssistant,
    entry: UniFiConnectConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up UniFi Connect buttons for supported devices."""
    coordinator = entry.runtime_data
    entities: list[ButtonEntity] = []
    for device in coordinator.data.values():
        actions = ACTION_MAPS.get(device_model(device), {})
        if "refresh_website" in actions:
            entities.append(UniFiConnectReloadButton(coordinator, device))
        if "reboot" in actions:
            entities.append(UniFiConnectRestartButton(coordinator, device))
    async_add_entities(entities)


class UniFiConnectReloadButton(UniFiConnectEntity, ButtonEntity):
    """Reloads the current web page (web mode)."""

    _attr_translation_key = "reload"
    _attr_name = "Reload page"
    _attr_icon = "mdi:reload"

    def __init__(self, coordinator: Any, device: dict[str, Any]) -> None:
        """Initialize the reload button."""
        super().__init__(coordinator, device)
        self._attr_unique_id = f"{self._device_id}-reload"

    async def async_press(self) -> None:
        """Reload the web page."""
        await self._async_action("refresh_website")


class UniFiConnectRestartButton(UniFiConnectEntity, ButtonEntity):
    """Restarts (reboots) the display."""

    _attr_translation_key = "restart"
    _attr_name = "Restart"
    _attr_device_class = ButtonDeviceClass.RESTART

    def __init__(self, coordinator: Any, device: dict[str, Any]) -> None:
        """Initialize the restart button."""
        super().__init__(coordinator, device)
        self._attr_unique_id = f"{self._device_id}-restart"

    async def async_press(self) -> None:
        """Reboot the display."""
        await self._async_action("reboot")

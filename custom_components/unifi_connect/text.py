"""Text platform for UniFi Connect (web URL)."""

from __future__ import annotations

from typing import Any

from homeassistant.components.text import TextEntity, TextMode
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
    """Set up UniFi Connect text entities for supported devices."""
    coordinator = entry.runtime_data
    entities: list[TextEntity] = [
        UniFiConnectUrlText(coordinator, device)
        for device in coordinator.data.values()
        if "load_website" in ACTION_MAPS.get(device_model(device), {})
    ]
    async_add_entities(entities)


class UniFiConnectUrlText(UniFiConnectEntity, TextEntity):
    """The web page URL shown in web mode."""

    _attr_translation_key = "url"
    _attr_name = "URL"
    _attr_icon = "mdi:web"
    _attr_mode = TextMode.TEXT
    _attr_native_min = 0
    _attr_native_max = 255

    def __init__(self, coordinator: Any, device: dict[str, Any]) -> None:
        """Initialize the URL text entity."""
        super().__init__(coordinator, device)
        self._attr_unique_id = f"{self._device_id}-url"

    @property
    def native_value(self) -> str | None:
        """Return the current web URL."""
        return self.shadow.get("currentHomePage")

    async def async_set_value(self, value: str) -> None:
        """Load a new web URL (also switches the display to web mode)."""
        await self._async_action("load_website", {"url": value})

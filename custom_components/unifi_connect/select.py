"""Select platform for UniFi Connect (display mode, media)."""

from __future__ import annotations

from typing import Any

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import UniFiConnectConfigEntry
from .const import ACTION_MAPS, DISPLAY_MODE_OPTIONS, MODE_TO_RAW, RAW_TO_MODE
from .entity import UniFiConnectEntity, device_model


async def async_setup_entry(
    hass: HomeAssistant,
    entry: UniFiConnectConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up UniFi Connect select entities for supported devices."""
    coordinator = entry.runtime_data
    entities: list[SelectEntity] = []
    for device in coordinator.data.values():
        actions = ACTION_MAPS.get(device_model(device), {})
        if "switch" in actions:
            entities.append(UniFiConnectModeSelect(coordinator, device))
        if "play" in actions:
            entities.append(UniFiConnectMediaSelect(coordinator, device))
    async_add_entities(entities)


class UniFiConnectModeSelect(UniFiConnectEntity, SelectEntity):
    """Selects the display mode (Web or Media)."""

    _attr_translation_key = "display_mode"
    _attr_name = "Display mode"
    _attr_options = DISPLAY_MODE_OPTIONS

    def __init__(self, coordinator: Any, device: dict[str, Any]) -> None:
        """Initialize the mode select."""
        super().__init__(coordinator, device)
        self._attr_unique_id = f"{self._device_id}-display-mode"

    @property
    def current_option(self) -> str | None:
        """Return the current display mode, if it is one we expose."""
        return RAW_TO_MODE.get(self.shadow.get("mode"))

    async def async_select_option(self, option: str) -> None:
        """Switch the display mode."""
        raw = MODE_TO_RAW.get(option)
        if raw is not None:
            await self._async_action("switch", {"mode": raw})


class UniFiConnectMediaSelect(UniFiConnectEntity, SelectEntity):
    """Selects the media/playlist to show from the Connect server (media mode)."""

    _attr_translation_key = "media"
    _attr_name = "Media"
    _attr_icon = "mdi:playlist-play"

    def __init__(self, coordinator: Any, device: dict[str, Any]) -> None:
        """Initialize the media select."""
        super().__init__(coordinator, device)
        self._attr_unique_id = f"{self._device_id}-media"

    @staticmethod
    def _label(playlist: dict[str, Any]) -> str:
        """Build a human-readable label for a playlist / media item."""
        name = playlist.get("name") or ""
        contents = playlist.get("contents") or []
        if (playlist.get("type") or "").upper() == "MEDIA" and contents:
            asset = (contents[0] or {}).get("asset") or {}
            if asset.get("name"):
                return f"Media: {asset['name']}"
        return name or playlist.get("id") or "unknown"

    @property
    def options(self) -> list[str]:
        """Return the available media/playlist labels."""
        return [self._label(playlist) for playlist in self.coordinator.playlists]

    @property
    def current_option(self) -> str | None:
        """Return the currently playing media/playlist, if any."""
        playlist_id = self.shadow.get("playlistId")
        for playlist in self.coordinator.playlists:
            if playlist.get("id") == playlist_id:
                return self._label(playlist)
        return None

    async def async_select_option(self, option: str) -> None:
        """Start playing the selected media/playlist."""
        for playlist in self.coordinator.playlists:
            if self._label(playlist) == option:
                await self._async_action("play", {"playlistId": playlist.get("id")})
                return

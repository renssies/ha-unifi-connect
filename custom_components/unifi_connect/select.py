"""Select platform for UniFi Connect (display mode, media)."""

from __future__ import annotations

from typing import Any

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import UniFiConnectConfigEntry
from .const import DISPLAY_MODE_OPTIONS, MODE_TO_RAW, RAW_TO_MODE
from .entity import UniFiConnectEntity, device_actions


async def async_setup_entry(
    hass: HomeAssistant,
    entry: UniFiConnectConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up UniFi Connect select entities for supported devices."""
    coordinator = entry.runtime_data
    entities: list[SelectEntity] = []
    for device in coordinator.data.values():
        actions = device_actions(device)
        if "switch" in actions:
            entities.append(UniFiConnectModeSelect(coordinator, device))
        if "play" in actions or "play_layout" in actions:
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
    """Selects the content (media, playlist or layout) to show (media mode).

    Combines the Connect server's playlists/media and layouts into one list,
    each label prefixed with its folder (when it has one).
    """

    _attr_translation_key = "media"
    _attr_name = "Media"
    _attr_icon = "mdi:playlist-play"

    def __init__(self, coordinator: Any, device: dict[str, Any]) -> None:
        """Initialize the media select."""
        super().__init__(coordinator, device)
        self._attr_unique_id = f"{self._device_id}-media"

    def _folder_prefix(self, folder_id: str | None) -> str:
        """Return ``"<folder> / "`` for a folder id, or an empty string."""
        name = self.coordinator.folders.get(folder_id or "")
        return f"{name} / " if name and name != "/" else ""

    def _playlist_label(self, item: dict[str, Any]) -> str:
        """Label a playlist/media item (MEDIA names come from the asset)."""
        if (item.get("type") or "").upper() == "MEDIA":
            asset = ((item.get("contents") or [{}])[0] or {}).get("asset") or {}
            name = asset.get("name") or item.get("name") or item.get("id")
        else:
            name = item.get("name") or item.get("id")
        return f"{self._folder_prefix(item.get('folder'))}{name}"

    def _layout_label(self, layout: dict[str, Any]) -> str:
        """Label a layout (name lives in metadata.page.layout)."""
        page = (layout.get("metadata") or {}).get("page") or {}
        name = page.get("layout") or layout.get("name") or layout.get("id")
        return f"{self._folder_prefix(layout.get('folder'))}{name}"

    def _content(self) -> dict[str, tuple[str, str]]:
        """Return ordered ``{label: (kind, content_id)}`` for playlists+layouts.

        ``kind`` is ``"playlist"`` (played via ``play {playlistId}``) or
        ``"layout"`` (played via ``play_layout {layoutId}``).
        """
        items: dict[str, tuple[str, str]] = {}
        for playlist in self.coordinator.playlists:
            if playlist.get("id"):
                items[self._playlist_label(playlist)] = ("playlist", playlist["id"])
        for layout in self.coordinator.layouts:
            if layout.get("id"):
                items[self._layout_label(layout)] = ("layout", layout["id"])
        return items

    @property
    def options(self) -> list[str]:
        """Return the available content labels."""
        return list(self._content())

    @property
    def current_option(self) -> str | None:
        """Return the currently shown content (playlist or layout), if any."""
        playlist_id = self.shadow.get("playlistId")
        layout_id = self.shadow.get("layoutId")
        for label, (kind, item_id) in self._content().items():
            if kind == "layout" and layout_id and item_id == layout_id:
                return label
            if kind == "playlist" and playlist_id and item_id == playlist_id:
                return label
        return None

    async def async_select_option(self, option: str) -> None:
        """Start showing the selected content."""
        item = self._content().get(option)
        if item is None:
            return
        kind, item_id = item
        if kind == "layout":
            await self._async_action("play_layout", {"layoutId": item_id})
        else:
            await self._async_action("play", {"playlistId": item_id})

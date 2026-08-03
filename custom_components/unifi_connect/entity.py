"""Base entity for UniFi Connect."""

from __future__ import annotations

from typing import Any

from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import ACTION_MAPS, DEFAULT_MAX_VOLUME, DOMAIN
from .coordinator import UniFiConnectCoordinator


def device_model(device: dict[str, Any]) -> str:
    """Return the device's model key (e.g. ``UC-Cast-Pro``)."""
    return device.get("model") or (device.get("type") or {}).get("name") or ""


def device_actions(device: dict[str, Any]) -> dict[str, str]:
    """Return the ``{action_name: action_id}`` map for a device's model.

    The status-endpoint action ids are per-model constants (the controller
    rejects the ids advertised in ``type.category.supportedActions``), so they
    are kept in ``ACTION_MAPS``.
    """
    return dict(ACTION_MAPS.get(device_model(device), {}))


def volume_max(device: dict[str, Any]) -> int:
    """Return the device's maximum volume (from features, else the default)."""
    volume = (device.get("features") or {}).get("volume") or {}
    return int(volume.get("max", DEFAULT_MAX_VOLUME))


class UniFiConnectEntity(CoordinatorEntity[UniFiConnectCoordinator]):
    """Common entity for a UniFi Connect device."""

    _attr_has_entity_name = True

    def __init__(
        self, coordinator: UniFiConnectCoordinator, device: dict[str, Any]
    ) -> None:
        """Initialize the entity from a device dict."""
        super().__init__(coordinator)
        self._device_id: str = device["id"]
        self._model: str = device_model(device)
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, self._device_id)},
            name=device.get("name") or self._model or self._device_id,
            manufacturer="Ubiquiti",
            model=self._model,
        )

    @property
    def device(self) -> dict[str, Any] | None:
        """Return the current device dict from the coordinator."""
        return self.coordinator.data.get(self._device_id)

    @property
    def shadow(self) -> dict[str, Any]:
        """Return the device's shadow (reported state), or an empty dict."""
        device = self.device
        return (device.get("shadow") or {}) if device else {}

    @property
    def available(self) -> bool:
        """Unavailable when the update failed, or the device is gone/offline."""
        device = self.device
        return (
            super().available
            and device is not None
            and bool(device.get("online", True))
        )

    async def _async_action(
        self, action_name: str, args: dict[str, Any] | None = None
    ) -> None:
        """Run a Connect action on this device and refresh state."""
        actions = device_actions(self.device) if self.device else {}
        action_id = actions.get(action_name)
        if action_id is None:
            msg = f"UniFi Connect: unsupported action '{action_name}'"
            raise HomeAssistantError(msg)
        await self.coordinator.client.async_perform_action(
            self._device_id, action_id, action_name, args
        )
        await self.coordinator.async_request_refresh()

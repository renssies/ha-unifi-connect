"""Base entity for UniFi Connect."""

from __future__ import annotations

from typing import Any

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import UniFiConnectCoordinator


def device_model(device: dict[str, Any]) -> str:
    """Return the device's model key (e.g. ``UC-Cast-Pro``)."""
    return device.get("model") or (device.get("type") or {}).get("name") or ""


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
        await self.coordinator.client.async_perform_action(
            self._device_id, self._model, action_name, args
        )
        await self.coordinator.async_request_refresh()

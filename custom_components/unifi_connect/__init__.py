"""The UniFi Connect integration.

Controls UniFi Connect devices (currently the DisplayCast Pro) through the
UniFi Connect controller API. Structured so more Connect products (EV Station,
Connect Display, DisplayCast, ...) can be added by extending ``ACTION_MAPS`` and
the per-platform capability checks.
"""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady

from .api import (
    UniFiConnectAuthError,
    UniFiConnectClient,
    UniFiConnectError,
)
from .const import (
    CONF_HOST,
    CONF_PASSWORD,
    CONF_USERNAME,
    CONF_VERIFY_SSL,
    DEFAULT_VERIFY_SSL,
    LOGGER,
    PLATFORMS,
)
from .coordinator import UniFiConnectCoordinator

type UniFiConnectConfigEntry = ConfigEntry[UniFiConnectCoordinator]


async def async_setup_entry(
    hass: HomeAssistant, entry: UniFiConnectConfigEntry
) -> bool:
    """Set up UniFi Connect from a config entry."""
    LOGGER.debug("Setting up UniFi Connect for %s", entry.data.get(CONF_HOST))

    client = UniFiConnectClient(
        host=entry.data[CONF_HOST],
        username=entry.data[CONF_USERNAME],
        password=entry.data[CONF_PASSWORD],
        verify_ssl=entry.data.get(CONF_VERIFY_SSL, DEFAULT_VERIFY_SSL),
    )

    try:
        await client.async_login()
    except UniFiConnectAuthError as err:
        await client.async_close()
        raise ConfigEntryAuthFailed(str(err)) from err
    except UniFiConnectError as err:
        await client.async_close()
        raise ConfigEntryNotReady(str(err)) from err

    coordinator = UniFiConnectCoordinator(hass, entry, client)
    try:
        await coordinator.async_config_entry_first_refresh()
    except Exception:
        await client.async_close()
        raise

    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(
    hass: HomeAssistant, entry: UniFiConnectConfigEntry
) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        await entry.runtime_data.client.async_close()
    return unload_ok

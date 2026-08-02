"""The UniFi Connect (DisplayCast Pro) integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import UniFiConnectClient, UniFiConnectError
from .const import (
    CONF_HOST,
    CONF_PASSWORD,
    CONF_PORT,
    CONF_USERNAME,
    CONF_VERIFY_SSL,
    DEFAULT_PORT,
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
        session=async_get_clientsession(hass),
        host=entry.data[CONF_HOST],
        port=entry.data.get(CONF_PORT, DEFAULT_PORT),
        username=entry.data[CONF_USERNAME],
        password=entry.data[CONF_PASSWORD],
        verify_ssl=entry.data.get(CONF_VERIFY_SSL, DEFAULT_VERIFY_SSL),
    )

    try:
        await client.async_login()
    except UniFiConnectError as err:
        raise ConfigEntryNotReady(str(err)) from err

    coordinator = UniFiConnectCoordinator(hass, client)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(
    hass: HomeAssistant, entry: UniFiConnectConfigEntry
) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)

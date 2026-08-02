"""Constants for the UniFi Connect (DisplayCast Pro) integration."""

from __future__ import annotations

from datetime import timedelta
from logging import Logger, getLogger

from homeassistant.const import Platform

LOGGER: Logger = getLogger(__package__)

DOMAIN = "unifi_connect"

PLATFORMS: list[Platform] = [Platform.MEDIA_PLAYER]

# Config entry keys.
CONF_HOST = "host"
CONF_PORT = "port"
CONF_USERNAME = "username"
CONF_PASSWORD = "password"  # noqa: S105
CONF_VERIFY_SSL = "verify_ssl"

DEFAULT_PORT = 443
DEFAULT_VERIFY_SSL = False

# How often the coordinator polls the UniFi controller for DisplayCast devices.
UPDATE_INTERVAL = timedelta(seconds=30)

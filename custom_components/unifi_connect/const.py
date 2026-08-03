"""Constants for the UniFi Connect integration."""

from __future__ import annotations

from datetime import timedelta
from logging import Logger, getLogger

from homeassistant.const import Platform

LOGGER: Logger = getLogger(__package__)

DOMAIN = "unifi_connect"

PLATFORMS: list[Platform] = [
    Platform.BUTTON,
    Platform.NUMBER,
    Platform.SELECT,
    Platform.SWITCH,
    Platform.TEXT,
]

# Config entry keys.
CONF_HOST = "host"
CONF_USERNAME = "username"
CONF_PASSWORD = "password"  # noqa: S105
CONF_VERIFY_SSL = "verify_ssl"

DEFAULT_VERIFY_SSL = False

UPDATE_INTERVAL = timedelta(seconds=30)

# Display modes: Home Assistant option value -> raw UniFi Connect mode.
MODE_WEB = "web"
MODE_MEDIA = "media"
DISPLAY_MODE_OPTIONS = [MODE_WEB, MODE_MEDIA]
MODE_TO_RAW = {MODE_WEB: "web", MODE_MEDIA: "digitalSignage"}
RAW_TO_MODE = {raw: mode for mode, raw in MODE_TO_RAW.items()}

# DisplayCast Pro reports no volume feature range; its volume scale is 0-40.
DEFAULT_MAX_VOLUME = 40

# Per-model action-name -> action UUID maps. Commands are sent by PATCHing the
# device's /status endpoint with the UUID. These are per-model constants: the
# controller validates the exact id (the ids advertised in the device's
# type.category.supportedActions are a different set and are rejected here), so
# they are maintained by hand. Add more models (EV Station, Connect Display,
# DisplayCast, ...) here; entities are created from the actions a model exposes.
ACTION_MAPS: dict[str, dict[str, str]] = {
    "UC-Cast-Pro": {
        "display_on": "ec009f8e-5e14-4b64-9af5-a0156f086548",
        "display_off": "939eaeae-8863-4134-be07-c72764c1c3dd",
        "switch": "145f081f-347f-402f-acc4-985764a32d4a",  # args: {"mode": ...}
        "rotate": "cac5cd87-0dab-4ebb-a6ed-ff99a6c571e5",  # args: {"scale": ...}
        "volume": "706b3ed5-f504-4390-9b8a-f9db7e65294b",  # args: {"value": int}
        "play": "cad6de47-3899-431e-a960-1511995aba3e",  # args: {"playlistId": ...}
        # play_layout id is unverified (taken from supportedActions); if layout
        # selection returns "action not found", replace it with the id the
        # Connect web UI sends when assigning a layout.
        "play_layout": "c17af3a0-0f5a-4731-8bab-9792010b6f08",  # args: {"layoutId"}
        "stop": "674cbd11-c441-4317-9306-d55dbf3f3147",
        "reboot": "41d99474-e8bc-48a2-8dae-de09a136750c",
        "start_locating": "44154a1f-ef9f-4f0e-986a-428019fcb426",
        "stop_locating": "bea18199-247c-4783-bc1d-50a54f28b3be",
        "load_website": "efc39277-4f65-4975-9636-ba7ce6adbb5a",  # args: {"url": ...}
        "refresh_website": "570eaf19-dbf0-4979-9b69-e597ab501aa6",
        "enable_auto_reload": "f0d0da6e-ab91-4614-affa-9eb49c54b09b",
        "disable_auto_reload": "12cb825f-b8f1-424c-b704-6aaef162c111",
        "load_youtube": "41aa66a9-30d3-4d4b-b3c6-e2cac20a3331",  # args: {"url": ...}
        "signage_screen_fit": "270d1236-be38-4ff5-a2f0-2c83efbf3b74",
    },
}

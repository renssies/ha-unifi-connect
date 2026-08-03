# UniFi Connect

A Home Assistant integration for **UniFi Connect** devices, focused on the
**DisplayCast Pro** (which the existing third-party integration does not
support). Built to be extended to more Connect products (EV Station, Connect
Display, DisplayCast, …).

## Setup

Add it via **Settings → Devices & Services → Add Integration → UniFi Connect** and
enter your **UniFi console** host, username, and password. It talks to the local
UniFi Connect API (`/proxy/connect/api/v2/...`); disable *Verify SSL* if the
console uses a self-signed certificate.

## Entities (DisplayCast Pro)

Each device is a HA device with:

| Entity | Type | Notes |
|--------|------|-------|
| Power | switch | Turns the display on/off. |
| Volume | number (slider) | Range from the device's reported max. |
| Display mode | select | **Web** or **Media**. |
| URL | text | Web page to show (web mode); setting it switches to web mode. |
| Reload page | button | Reloads the current web page. |
| Auto reload | switch | Auto-reload the web page. |
| Media | select | Choose media/playlist from the Connect server (media mode). |
| Restart | button | Reboots the display. |

**When the device is unreachable, all its entities become _unavailable_.**

### How it works

Commands are sent by PATCHing `/proxy/connect/api/v2/devices/{id}/status` with a
per-model action UUID (see `ACTION_MAPS` in `const.py`). State is polled from the
device `shadow`. To support another Connect model, add its action map and the
capability-gated entity checks pick up the rest.

> ⚠️ The DisplayCast Pro action UUIDs are taken from a known-working reference
> integration. If your controller reports different UUIDs, commands may need the
> map updated (or dynamic action resolution added).

## Installation (HACS custom repository)

1. In HACS → *Integrations* → ⋮ → **Custom repositories**, add this repo's URL
   with category **Integration**.
2. Install **UniFi Connect**, then restart Home Assistant.
3. Add it via **Settings → Devices & Services → Add Integration → UniFi Connect**.

## Local development & debugging

This repo is developed alongside the sibling integrations in this workspace.
See the shared `../dev/` Docker environment for running Home Assistant with all
integrations mounted and `debugpy` remote debugging enabled. See
[../dev/README.md](../dev/README.md).

## License

[MIT](LICENSE)

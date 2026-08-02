# UniFi Connect (DisplayCast Pro)

A fresh Home Assistant integration to control the **UniFi DisplayCast Pro**, which the existing third-party UniFi Connect integration does not support.

> ⚠️ **Scaffold / work in progress.** This repository currently contains a
> loadable skeleton so the integration can be installed and debugged inside a
> Home Assistant test environment. Functional behaviour is stubbed with TODOs.

## Installation (HACS custom repository)

1. In HACS → *Integrations* → ⋮ → **Custom repositories**, add this repo's URL
   with category **Integration**.
2. Install **UniFi Connect (DisplayCast Pro)**, then restart Home Assistant.
3. Add it via **Settings → Devices & Services → Add Integration → UniFi Connect (DisplayCast Pro)**.

## Local development & debugging

This repo is developed alongside the sibling integrations in this workspace.
See the shared `../dev/` Docker environment for running Home Assistant with all
integrations mounted and `debugpy` remote debugging enabled. See
[../dev/README.md](../dev/README.md).

## License

[MIT](LICENSE)

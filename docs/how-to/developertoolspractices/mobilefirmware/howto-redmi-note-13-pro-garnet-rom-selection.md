---
title: Select and Recover Redmi Note 13 Pro 5G / POCO X6 5G (garnet) Firmware
diataxis: How-to Guide
domain: developer-tools-practices
topic: mobile-firmware
source: DEV.to Tech News
source_url: https://dev.to/doctorfixpro/redmi-note-13-pro-5g-poco-x6-5g-garnet-every-rom-that-still-ships-builds-4g1k
date: '2026-12-30'
keywords:
- knowledge-base
- mobile-firmware
- developer-tools-practices
- how-to
---
# Select and Recover Redmi Note 13 Pro 5G / POCO X6 5G (garnet) Firmware

The Redmi Note 13 Pro 5G and POCO X6 5G share the `garnet` codename. A ROM built for another codename can brick the phone. The article recommends matching the codename, keeping a stock image for recovery, and using the supplied recovery image before a custom ROM.

## Procedure

1. **Back up everything that cannot be re-downloaded.** Unlocking the bootloader wipes data.
2. **Verify `garnet` on the phone itself**, using Settings → About phone or the fastboot product line.
3. **Unlock through Xiaomi's own tool** and observe the required waiting period; the article warns against unofficial workarounds.
4. **Prepare the recovery image.** The index listed Recovery R12.0_3 from 2026-12-12 at 47.1 MB.
5. **Flash the recovery image, then boot into recovery and format data.** The article specifically says to format data, not merely wipe cache, before installing a ROM from another ROM generation.
6. **Sideload or install the ROM zip**, then install any separate Google apps before the first boot if needed.
7. **Reboot and allow a long first boot.** The article says ten minutes can be normal.
8. **For recovery, use the matching stock firmware.** The index listed OS3.0.301.0.WNRINXM (India, 2026-11-12, 7.30 GB) and the newer OS3.0.303.0.WNRIDXM (2026-11-11). Use the vendor's fastboot tooling and verify hashes.

The article's date-sensitive ROM choices included LineageOS 24.0 (2026-12-30, 1.55 GB), Evolution X 12.5 (2026-12-23, 3.02 GB), and crDroid 13.2 (2026-12-11, 1.84 GB). Always follow the ROM maintainer's current instructions; this summary is not a substitute for device-specific commands.

Flashing is at your own risk and can brick the device.

## References

- [Original article with build comparison and general steps](https://dev.to/doctorfixpro/redmi-note-13-pro-5g-poco-x6-5g-garnet-every-rom-that-still-ships-builds-4g1k)
- [Device index with direct links and SHA-256 hashes](https://elfaresgsm.github.io/doctorfixpro/device/garnet.html)

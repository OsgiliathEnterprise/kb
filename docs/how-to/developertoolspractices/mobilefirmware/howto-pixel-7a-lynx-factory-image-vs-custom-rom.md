---
title: Choose and Recover a Pixel 7a (lynx) Factory Image or Custom ROM
diataxis: How-to Guide
domain: developer-tools-practices
topic: mobile-firmware
source: DEV.to Tech News
source_url: https://dev.to/doctorfixpro/pixel-7a-lynx-factory-image-or-custom-rom-and-how-to-go-back-5426
date: '2026-12-30'
keywords:
- knowledge-base
- mobile-firmware
- developer-tools-practices
- how-to
---
# Choose and Recover a Pixel 7a (lynx) Factory Image or Custom ROM

The `lynx` codename is the key compatibility constraint. The article distinguishes Google factory images, captured Android dumps, and custom ROMs, and recommends keeping a matching factory image as a recovery path.

## Procedure

1. **Back up data that cannot be restored.** Unlocking the bootloader wipes the phone and is not reversible by re-locking.
2. **Verify the device codename and current firmware.** Use `lynx` files only for this device; do not rely on the marketing model name alone.
3. **Choose the image type.** A factory image restores Google's complete build. An Android dump is a captured partition image for repair or reverse engineering, not a normal working-system installer. A custom ROM replaces the system with a community build.
4. **For a custom ROM, match firmware first.** If the ROM expects a newer vendor or bootloader version, flash the matching Google factory image first, then follow the ROM maintainer's recovery and installation instructions.
5. **Keep recovery in order.** The article's general sequence is backup, unlock, factory image if needed, recovery, ROM, and reboot. It does not provide device-specific fastboot commands; use Google's official instructions and the ROM maintainer's documentation.
6. **Install Google apps before first boot if required.** Verify file hashes on the device index rather than trusting an unmatched download.

The article's index listed, as of late December 2026, LineageOS 24.0 (2026-12-25, 1.45 GB), Google factory image CP4A.261205.008.B2 (2026-12-05), Evolution X 12.4 (2026-11-28, 2.98 GB), and several other builds. These are date-sensitive choices, not permanent recommendations.

Flashing is at your own risk and can brick the device.

## References

- [Original article with build comparison and general steps](https://dev.to/doctorfixpro/pixel-7a-lynx-factory-image-or-custom-rom-and-how-to-go-back-5426)
- [Device index with direct links and hashes](https://elfaresgsm.github.io/doctorfixpro/device/lynx.html)

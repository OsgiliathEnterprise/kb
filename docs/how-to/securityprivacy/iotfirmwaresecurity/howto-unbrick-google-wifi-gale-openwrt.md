---
title: 'Unbricking Walled Google WiFi Pucks (AC-1304 ''Gale'') for OpenWrt: SuzyQ
  Debug Console and the Write-Protect Screw'
diataxis: How-to Guide
domain: security-privacy
topic: iot-firmware-security
source: HackerNews / ollyconn.com
source_url: https://ollyconn.com/2026/05/27/unbricking-six-google-wifi-pucks/
date: '2026-12-10'
keywords:
- knowledge-base
- iot-firmware-security
- security-privacy
- how-to
---
# Unbricking Walled Google WiFi Pucks (AC-1304 'Gale') for OpenWrt

## When to use this

You have Google WiFi pucks (model **AC-1304**, codename **Gale**, Qualcomm **IPQ4019** SoC) that auto-updated to the final Google firmware and now **refuse the standard OpenWrt install**: boot dance → brief ping → **purple LED loop** → reboot. The community "accepted remedies" were a CH341A SPI programmer plus an unpublished older Gale coreboot, or buying more pucks. Neither is needed.

## Root cause: the wall is a missing flashrom, not signature enforcement

The published kkestell procedure (open case → hold reset → press internal switch **SW7** → boot USB stick with the OpenWrt factory image → SSH to 192.168.1.1 → `dd` the image to eMMC) works on never-walled pucks. On auto-updated pucks it fails, and forum consensus blamed a **stricter signature-enforcement step** in newer Google firmware.

The serial trace shows that theory is **wrong**. On a walled puck the boot trace shows RSA signature verification *passing* outright and a newer kernel cmdline (`dm_verity.dev_wait=1`, different PARTUUID/product `4FPD3R`). The real wall: **the auto-updated firmware does not ship `flashrom`**, so the script step that sets the USB-boot unlock flag **silently no-ops**. The device still requires dev mode + `enable_dev_usb_boot` to boot unsigned kernels over USB — and the unlock flag was never actually set. Dumb, fixable, ~10 min/puck once known.

![Gale unbrick flow](diagram-gale-unbrick-flow.svg)

## Procedure

### 1. Get a debug console (the $7 cable)

The puck's single USB-C port exposes ChromeOS **CCD (Coreboot Console on Device)** debug consoles when forced into **Debug Accessory Mode** by a **SuzyQ**-style cable — a passive USB-A→USB-C adapter with specific bias resistors on the CC lines (e.g. "GSC Debug Board v4.1.0", ~$7). It also powers the puck (500 mA @ 5 V is enough to boot it — no separate brick).

- **Linux**: you get `/dev/ttyUSB*` immediately (permissive fallback driver for vendor-class interfaces).
- **macOS**: the device enumerates (`ioreg -p IOUSB -l -w 0 | grep "Gale debug"` → `Google Inc. (0x18d1) "Gale debug" (0x500f)`, three interfaces) but **no TTY is created**, because the debug interfaces are vendor-class (`bInterfaceClass = 0xFF`), not CDC-ACM, and macOS only auto-binds `/dev/cu.usbmodem*` to CDC-ACM. Write ~40 lines of **pyusb** to open the AP interface and read bulk endpoints — you then stream the full coreboot/vboot/depthcharge trace across power cycles.

What the trace tells you: `coreboot ... bootblock start`, `VbBootDeveloper() - trying fixed disk`, key-block RSA result, `Checking key block hash only...` (dev-signed fallback), modified cmdline, `Exiting depthcharge with code 4`, and finally the **Developer Console** prompt — including the hint command `enable_dev_usb_boot`.

### 2. Remove the write-protect screw

Open the case. Next to the **H1 chip** there is a **silver screw with a conductive washer** on the mainboard — that is the factory **write-protect strap**. Pull it → the device can enter dev mode. (On the working puck it was already absent/bridged differently; this single screw was "basically the whole game".)

### 3. Enable unsigned USB boot from the chronos shell

Boot into the stock firmware's **chronos shell over the debug UART** (available once dev mode is reachable) and run:

```
enable_dev_usb_boot
```

This sets the flag the broken unlock script silently skipped.

### 4. Run the standard kkestell flow

Now the original flow works unchanged: hold reset, plug power (amber LED), release, press **SW7** (rapid blue = depthcharge reading USB stick, solid blue = kernel loads), SSH in at 192.168.1.1, `dd` the OpenWrt factory image to eMMC, reboot. Result: OpenWrt 25.12.4 on Gale, e.g. **cake SQM at 285/285 Mbit** against a 263 ms bufferbloat baseline.

## What did NOT work (documented dead ends)

- Re-flashing via Google's **OnHub Recovery Utility** Chrome extension — it only ships the latest (walled) firmware.
- **Galeforce** (rooted Google fork) — its changes get reverted by the walled firmware.
- CH341A SPI programmer — would work in theory but needs an older Gale coreboot image that nobody publishes; the chrome-ec `usb_spi.h` raiden protocol probing was a rabbit hole.
- USB hub instead of SuzyQ for the second port — reproduces the purple loop exactly.
- **SuzyQ's own SPI bridge** — the cable exposes a third interface (`bInterfaceSubClass = 0x51`, `USB_SUBCLASS_GOOGLE_SPI`, the flashrom `raiden_debug_spi` protocol), but a JEDEC ID read (opcode `0x9F`) returns `status=0x0005` = "SPI bridge disabled". Enabling it needs `gsctool ccd-set FlashAP`, and Gale doesn't expose the `USB_SUBCLASS_GOOGLE_UPDATE` interface gsctool talks to.
- **Vendor control-transfer fuzzer** — all 256 `bRequest` values × 4 `bmRequestType` variants on device and each interface: **1024 transfers, every one STALL**. Gale's H1 firmware implements zero vendor-specific control handlers.
- **GSC console (`ccd open`)** — Gale's H1 is a stripped-down Cr50 with `bNumInterfaces = 3` (0: EC_PD, 1: AP, 3: SPI); the console interface 2 of a Chromebook simply isn't there.
- UX trap worth knowing: `enable_dev_usb_boot` prints **SUCCESS while silently failing** (the underlying crossystem error is swallowed), which cost the author ~2 hours.

## Method note: AI pair-programming on hardware

The author used Claude as a patient rubber-duck that reads traces and drafts libusb code fast, but Claude **confidently misdiagnosed** five pucks as needing the $30 SPI programmer + unpublished coreboot. The fix came from the human physically inspecting the open board and spotting the screw. Lesson: treat the model's "this is impossible / needs exotic hardware" conclusions as a hypothesis to exhaust against the actual physical surface area, not a verdict.

## Code and artifacts

- **jconnolly/google-wifi-suzyq-console-macos** (tools `gale-sniff-all` with auto-reconnect — the SuzyQ powers the puck so power-cycling drops the USB device — `gale-spi-probe`, `gale-ctrl-fuzz`, `docs/unlock-walled-puck.md` recipe, full serial `captures/`): [https://github.com/jconnolly/google-wifi-suzyq-console-macos](https://github.com/jconnolly/google-wifi-suzyq-console-macos)

## References

- **Original write-up (ollyconn)**: [https://ollyconn.com/2026/05/27/unbricking-six-google-wifi-pucks/](https://ollyconn.com/2026/05/27/unbricking-six-google-wifi-pucks/)
- **kkestell OpenWrt-on-Google-WiFi guide**: [https://github.com/kkestell/openwrt-on-google-wifi](https://github.com/kkestell/openwrt-on-google-wifi)
- **OpenWrt forum thread (papdee's procedure, walled-puck reports)**: [https://forum.openwrt.org/t/finally-installed-openwrt-on-my-google-wifi-ac-1304/183541](https://forum.openwrt.org/t/finally-installed-openwrt-on-my-google-wifi-ac-1304/183541)
- **OpenWrt wiki — Google WiFi (Gale)**: [https://openwrt.org/toh/google/wifi](https://openwrt.org/toh/google/wifi)
- **chromium hdctools CCD documentation**: [https://chromium.googlesource.com/chromiumos/third_party/hdctools/+/HEAD/docs/ccd.md](https://chromium.googlesource.com/chromiumos/third_party/hdctools/+/HEAD/docs/ccd.md)
- **gsc-debug-board (SuzyQ clone hardware)**: [https://github.com/ChocolateLoverRaj/gsc-debug-board](https://github.com/ChocolateLoverRaj/gsc-debug-board)
- Related in KB: Eufy HomeBase 2 UART/credential teardown (`explanation-eufy-homebase2-firmware-wifi-credentials-uart.md`)

---
title: Build an ESP32-S3 Round Gauge with OBD, offline PMTiles, and Android turns
diataxis: How-to Guide
domain: programming
topic: c
source: HackerNews
source_url: https://github.com/zhengnanli/round-gauge
date: 2026-12-28
keywords:
- knowledge-base
- c
- programming
- how-to
---
# Build an ESP32-S3 Round Gauge with OBD, offline PMTiles, and Android turns

## Goal and architecture

The Round Gauge project targets a Waveshare ESP32-S3-Touch-AMOLED-1.75 board with a 466 × 466 pixel round display. It combines an LVGL 9.4 interface, a Bluetooth LE OBD/ELM327 adapter, offline OpenStreetMap vector tiles in PMTiles format, and an optional Android 13+ phone link for position and turn instructions.

The data paths are distinct: the board reads vehicle data over BLE, draws maps from an SD card, and receives position/turn data from the phone. If the card lacks a region, the phone can fetch roads from OpenFreeMap and send them over Bluetooth. The board has no satellite receiver.

## Procedure

1. Install and activate ESP-IDF 6.1 in a shell, then build and flash for the ESP32-S3:

   ```bash
   idf.py set-target esp32s3
   idf.py build
   idf.py -p /dev/ttyACM0 flash
   ```

   The repository also provides `tools/install.sh` for the build/flash steps and a startup check. Use the port appropriate for the board.

2. Optionally create offline maps. The map script downloads OpenStreetMap data from Geofabrik and converts it with Planetiler; Java 21 is required for Planetiler:

   ```bash
   tools/make_map.sh ~/maps us/california/norcal europe/monaco
   ```

   Copy the resulting `.pmtiles` files to the top folder of a FAT32 SD card. The README allows up to eight files of at most 2 GB each. It expects vector tiles at zoom 14 with OpenMapTiles layers, plain or gzip. Northern California with San Francisco is given as a 227 MB example.

3. Connect the OBD adapter. The gauge looks for an adapter named `IOS-Vlink`; for another adapter, open Settings → Bluetooth → Scan. Most adapters accept one connection, so close other OBD applications first. The README says the adapter link was tested with a computer running `tools/fake_adapter.py`, not yet in a car.

4. Optionally build the Android companion app:

   ```bash
   cd phone
   ./gradlew assembleDebug
   adb install -r app/build/outputs/apk/debug/app-debug.apk
   ```

   Start the app and allow notification access so it can read Google Maps route notifications. The app understands English and Chinese. Google does not share the route itself, so the gauge cannot draw the route; it displays the arrow, distance, street, and arrival time supplied by the phone.

5. Use the interface controls: swipe for faces, swipe down or press and hold for settings, tap the map to change style, and tap the G meter to zero it at standstill. The BOOT button changes face, switches units, or reconnects the adapter depending on click count; the PWR button controls screen power and brightness.

## Safety and privacy checks

- Do not operate the gauge while driving; the project explicitly warns against this.
- Position goes to the gauge only. Without a map card, OpenFreeMap sees which roughly 2 km map squares the phone requests.
- The Bluetooth service has no pairing. While no phone is connected, a nearby device can send a map. Treat that as a trust boundary when using the device in public or shared vehicles.
- The README describes local map storage and phone-only position sharing; verify the actual firmware and app before relying on those privacy claims.

[Excalidraw diagram: Round Gauge OBD, map, phone, and fallback flow](howto-build-esp32-round-gauge.svg)

## Validation status

This note is based on the repository README and its linked documentation. The display, map, and phone link are described as running on the board, while the OBD adapter link was tested with a simulated adapter. No ESP32 board, vehicle, or Android phone was available for local validation in this research run.

## References

- [Round Gauge repository and README](https://github.com/zhengnanli/round-gauge)
- [Waveshare ESP32-S3-Touch-AMOLED-1.75 documentation](https://docs.waveshare.com/ESP32-S3-Touch-AMOLED-1.75)
- [ESP-IDF ESP32-S3 getting started](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/get-started/)
- [PMTiles format documentation](https://docs.protomaps.com/pmtiles/)

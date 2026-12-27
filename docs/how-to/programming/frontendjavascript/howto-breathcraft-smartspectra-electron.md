---
title: Run BreathCraft with the SmartSpectra Electron SDK
diataxis: How-to Guide
domain: programming
topic: frontend-javascript
source: DEV.to Tech News
source_url: https://dev.to/robinamirbahar/breathcraft-a-cozy-bio-responsive-ocean-cove-powered-by-presage-smartspectra-sdk-50mo
date: '2026-12-26'
keywords:
- knowledge-base
- frontend-javascript
- programming
- how-to
---
# Run BreathCraft with the SmartSpectra Electron SDK

BreathCraft is an Electron desktop app that uses `@smartspectra/node-sdk@3.5.0` to turn camera-derived breathing signals into a canvas animation. The project repository and official SDK documentation confirm the main integration and privacy settings below.

## Install and run

Prerequisites from the official SDK documentation: Node.js 20 or later, Electron 28 or later for Electron integration, and an API key. Linux x64/ARM64 requires glibc 2.35 or later. The native runtime is shipped in platform-specific npm packages.

```bash
git clone https://github.com/RobinaMirbahar/breathcraft-presage.git
cd breathcraft-presage
npm install
cp .env.example .env
# Edit .env and set SMARTSPECTRA_API_KEY
npm start
npm test
```

The repository reports 8 passing unit tests; these commands were not executed in this research run.

## Architecture

![Diagram 1 — howto-breathcraft-smartspectra-electron](howto-breathcraft-smartspectra-electron-excalidraw-1.svg)

- The main process uses native capture with `sdk.useCamera(CameraSelection.default, { width: 640, height: 480, fps: 30 })`; the preview is downsampled to 10 FPS.
- The preload bridge decodes protobuf metrics and coerces cross-realm `Uint8Array` values before the renderer receives plain objects.
- The renderer applies EMA smoothing (`alpha = 0.22`) and drives the Canvas world.
- The default metric bundle is CPU-native `breathingMetrics` (`[0, 1, 2]`); `PULSE_RATE` (metric `15`) is an opt-in for supported GPU/platform combinations.

## Privacy and telemetry

Camera or SDK initialization must wait for explicit consent. The repository says frames are processed locally and discarded, with no video files, database, `localStorage`, or cloud backend; these are project claims, not an independent audit.

The raw SDK telemetry default is **on**. It can send aggregate session summaries and full device-readiness diagnostics, including device/OS details and potentially identifying free-text diagnostics, although not raw video frames or measured physiological values. BreathCraft explicitly sets `enableTelemetry: false` by default and exposes telemetry only as an unchecked opt-in.

## References

- [DEV.to RSS article: BreathCraft](https://dev.to/robinamirbahar/breathcraft-a-cozy-bio-responsive-ocean-cove-powered-by-presage-smartspectra-sdk-50mo)
- [BreathCraft project repository](https://github.com/RobinaMirbahar/breathcraft-presage)
- [Official SmartSpectra Node.js and Electron SDK documentation](https://presagetech.com/docs/smartspectra-sdk/nodejs)
- [Official SmartSpectra telemetry and privacy documentation](https://presagetech.com/docs/smartspectra-sdk/telemetry-and-privacy)

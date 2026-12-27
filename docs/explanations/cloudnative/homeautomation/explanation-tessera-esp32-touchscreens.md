---
title: 'Tessera: ESP32 touchscreens managed by Home Assistant'
diataxis: Explanation
domain: cloud-native
topic: home-automation
source: HackerNews
source_url: https://github.com/MaxGramser/homeassistant_espscreen
date: '2026-12-26'
keywords:
- knowledge-base
- home-automation
- cloud-native
- explanations
---
# Tessera: ESP32 touchscreens managed by Home Assistant

Tessera, formerly ESP Screens, is a Home Assistant add-on and companion app for ESP32 touchscreen panels. The repository describes an add-on/app version 0.3.18 and panels from roughly 2.8 to 10.1 inches, including CYD, Guition, and Waveshare hardware.

## Architecture and workflow

Panels are organized into tiles with up to eight pages. A drag-and-drop editor builds screens without YAML, MQTT, or an API token. The Home Assistant app sends the screen definition to the panel. Initial flashing is over USB; subsequent updates can happen over Wi-Fi. A custom YAML file for one screen is documented as surviving panel updates.

The supported controls include lights, climate, blinds, vacuum, media, and cameras, depending on hardware and integration. E-ink devices are handled by a separate Tesserae project rather than the same touchscreen workflow.

## Evaluation notes

Before deploying, verify that the exact board is supported, install the add-on repository, and test tile updates in a disposable Home Assistant environment. The project is funded through GitHub Sponsors, OpenCollective, and Patreon. Current releases are AGPLv3; releases up to 0.4.38 were MIT licensed. This note describes the published design and was not validated by an installation test.

## References

- [Tessera repository](https://github.com/MaxGramser/homeassistant_espscreen)
- [Tessera quick-start documentation](https://github.com/MaxGramser/homeassistant_espscreen/blob/main/docs/EASY_SETUP.md)

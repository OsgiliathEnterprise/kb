---
title: Diagnose Home Assistant local voice latency by pipeline stage
diataxis: How-to Guide
domain: cloud-native
topic: home-automation
source: DEV.to Tech News
source_url: https://dev.to/gaialabs/home-assistant-local-voice-is-slow-for-one-of-four-reasons-measure-the-stage-before-you-buy-28ba
date: 2026-12-31
keywords:
- knowledge-base
- home-automation
- cloud-native
- how-to
---
# Diagnose Home Assistant local voice latency by pipeline stage

A slow local voice assistant is not necessarily a slow computer. The source article separates the Wyoming-style pipeline into four stages and recommends measuring each one before buying hardware. The procedure below is a synthesis of that article; it was not tested in a local Home Assistant installation during this research run.

![Four stages of a local voice pipeline](home-assistant-voice-pipeline.svg)

## 1. Establish a per-stage baseline

For each stage, record the median and worst-case latency. Change one variable at a time and keep the measurements so later changes remain experiments rather than impressions.

## 2. Check wake-word detection

If the satellite takes a beat to notice speech or only responds to shouting, treat acoustics before compute:

- Place the satellite at ear height with line of sight to where people stand.
- Move it away from televisions, reverberant rooms, and the loudest speaker.
- Avoid compensating for poor placement by simply lowering detection thresholds.

## 3. Measure speech-to-text

Hardware matters here, but model size is a CPU budget rather than an accuracy trophy:

- Choose the smallest Whisper model that transcribes your household's accents reliably.
- Measure that model in a quiet room before upgrading it.
- For a fixed command vocabulary, consider grammar-based speech-to-phrase matching instead of general transcription; it can be dramatically faster because it matches known sentences rather than transcribing arbitrary speech.

## 4. Check intent resolution

A correct transcript that triggers the wrong room can feel like a failure:

- Give entities distinctive names and avoid aliases that collide across rooms.
- Assign areas to satellites and entities so phrases such as "turn off the lights" resolve against the intended space.

## 5. Measure text-to-speech and response length

If the action happens but the reply lags, check whether the pipeline is synthesizing long text. Keep command replies short and deterministic. Put an LLM conversation agent on a separate, deliberate path for open-ended questions rather than making every command wait for generated paragraphs.

## 6. Keep voice actions authenticated

Voice is an unauthenticated channel: anyone in earshot, or a recording, can speak to it. Lights, scenes, and media may be acceptable voice controls, but door locks, garage doors, and alarm disarming should require an authenticated confirmation such as a phone notification action button.

## References

- [DEV.to: Home Assistant local voice is slow for one of four reasons](https://dev.to/gaialabs/home-assistant-local-voice-is-slow-for-one-of-four-reasons-measure-the-stage-before-you-buy-28ba)

---
title: Kanti Tiny On-device Text-to-Speech
diataxis: Explanation
domain: ai-machine-learning
topic: generative-media
source: HackerNews
source_url: https://kantiai.com/kanti-tiny
date: '2026-12-29'
keywords:
- knowledge-base
- generative-media
- ai-machine-learning
- explanations
---
# Kanti Tiny On-device Text-to-Speech

Kanti Tiny is an open-source speech engine written in C99 and released under Apache-2.0. It converts text into PCM audio on resource-constrained hardware without sending text or audio to a cloud speech service. The article compares a desktop executable, an ESP32-S3 build, and a browser WebAssembly build using the same engine and weights.

## Reported architecture and resource use

The article reports these desktop-to-board facts:

| Property | Desktop reference | ESP32-S3 |
| --- | --- | --- |
| Total artifact | 2.9 MB | 259,878 bytes |
| Speech data | Embedded in desktop package | 227,686 bytes |
| Executable | Native binary | 32,192 bytes |
| Output | PCM waveform | 24 kHz mono 16-bit PCM |
| Typical RAM use | Measured per process | About 0.5 MB |

The ESP32-S3 build occupies about 0.26 MB in total. The report gives 287 KB for ESP32-C3, but explicitly says that board was tested only for size or through emulation. Treat the other board sizes as estimates rather than measured runtime results.

Text is tokenized and mapped to stored speech units, then rendered into a waveform. The source states that generation takes about six seconds per one second of speech on the ESP32-S3. A longer example phrase took 9.96 seconds. This is not real-time conversational speech, but it is useful for scheduled alerts and local playback.

## Browser execution

The WebAssembly build uses the same engine and weights. The article says 50 test sentences matched the desktop sample-for-sample, while also recommending listening tests for pronunciation. That comparison checks waveform equivalence, not intelligibility or accent quality.

Kanti's separate desktop release describes a 33.5M-parameter model at 44.1 kHz in Python/ONNX. Those are different implementation paths from the tiny C99 engine and should not be compared using only file size or parameters.

## Practical constraints

- A small binary does not imply high voice quality; evaluate the target use case by listening.
- Microcontroller performance depends on the specific board, optimization, RAM, storage, and clock configuration.
- PCM output can be played directly but needs appropriate buffering and audio hardware.
- The browser build avoids a cloud API, but still needs the Wasm artifact and weights available locally.

## References

- [Kanti Tiny article with measured board resource data](https://kantiai.com/kanti-tiny)
- [Kanti Tiny source repository](https://github.com/kantiai/kanti-tiny)
- [Kanti project site](https://kantiai.com/)

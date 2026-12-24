---
title: Trim an MP3 by walking frames without ffmpeg
diataxis: Example
domain: programming
topic: video-encoding
source: DEV.to
source_url: https://dev.to/jay_songletter/trimming-an-mp3-without-ffmpeg-building-the-preview-for-a-custom-wedding-song-2oin
date: '2026-12-24'
keywords:
- knowledge-base
- video-encoding
- programming
- examples
---
# Trim an MP3 by walking frames without ffmpeg

An MP3 is a sequence of frames, each with a 4-byte header and compressed audio. For MPEG-1 Layer III, a frame contains 1,152 samples; lower sample-rate versions contain 576. Therefore a 48 kHz frame lasts `1152 / 48000 = 24 ms`, and a 44.1 kHz frame lasts about 26.12 ms.

The article's frame-size calculation is:

```javascript
const samples = version === 3 ? 1152 : 576;
const length = Math.floor((samples / 8) * kbps * 1000 / sampleRate) + padding;
const seconds = samples / sampleRate;
```

At 128 kbps and 48 kHz, the result is exactly 384 bytes. At 44.1 kHz it is 417.96 bytes, so encoders alternate 417- and 418-byte frames using the padding bit. Ignoring padding loses synchronization after the first padded frame.

## Walking the file safely

1. Parse the sync bits and the version, layer, bitrate index, sample-rate index, and padding fields from the header.
2. If an ID3 tag is present, decode its size as four 7-bit fields, not as a normal 32-bit integer.
3. Accept a sync pattern only when another valid frame starts at the computed end offset; this reduces false positives.
4. Skip an initial `Xing`, `Info`, or `VBRI` metadata frame when making a preview, or players may report the original duration and seek table.
5. Stop at the requested duration and return `bytes.slice(start, end)`.

![Diagram 1 — example-mp3-frame-walking-without-ffmpeg](example-mp3-frame-walking-without-ffmpeg-excalidraw-1.svg)

This approach measures duration and cuts at the end without decoding or re-encoding. It cannot safely cut the beginning because MP3's bit reservoir may reference preceding frames, and it cannot create a musical fade without decoding samples. Variable-bitrate files also make `size * 8 / bitrate` unreliable. The article's measurements came from its own sample songs and were compared with macOS `afinfo`; treat them as examples, not universal benchmarks.

## References

- [DEV.to: Trimming an MP3 Without ffmpeg](https://dev.to/jay_songletter/trimming-an-mp3-without-ffmpeg-building-the-preview-for-a-custom-wedding-song-2oin)

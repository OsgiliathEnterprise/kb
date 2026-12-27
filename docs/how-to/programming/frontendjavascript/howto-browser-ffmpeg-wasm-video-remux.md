---
title: Browser-local video audio cleanup with single-thread FFmpeg.wasm
diataxis: How-to Guide
domain: programming
topic: frontend-javascript
source: DEV.to Tech News
source_url: https://dev.to/jieying_dev/zero-upload-video-audio-cleanup-in-the-browser-single-thread-ffmpegwasm-cv-copy-without-3p3h
date: '2026-12-27'
keywords:
- knowledge-base
- frontend-javascript
- programming
- how-to
---
# Browser-local video audio cleanup with single-thread FFmpeg.wasm

For a tool that only replaces or removes an audio track, keep the original video in the browser and remux locally instead of uploading and re-encoding every video frame on a server.

## 1. Use the single-thread core to avoid cross-origin isolation headers

The multi-threaded FFmpeg.wasm build requires `SharedArrayBuffer`, which normally forces `Cross-Origin-Opener-Policy: same-origin` and `Cross-Origin-Embedder-Policy: require-corp`. Those headers can break third-party checkout redirects, analytics, and external media in Safari and Chrome.

The article pins the single-threaded **`@ffmpeg/core@0.12.10`** and loads it lazily when export is requested. As a version-maintenance check, npm listed **0.13.0** as the latest release on 2026-12-21; pin and test a known version rather than assuming compatibility with an untested upgrade.

## 2. Copy the video stream and encode only the new audio

```typescript
export function buildRemuxMp4Args(
  videoInput: string,
  cleanAudioInput: string,
  outputName: string,
): string[] {
  return [
    "-i", videoInput,
    "-i", cleanAudioInput,
    "-map", "0:v:0",
    "-map", "1:a:0",
    "-c:v", "copy",
    "-c:a", "aac",
    "-b:a", "192k",
    "-shortest",
    "-movflags", "+faststart",
    outputName,
  ];
}
```

`-c:v copy` copies the video stream without re-encoding it. The replacement audio is encoded as AAC. For simple muting, the equivalent pattern is `-c:v copy -an`.

## 3. Downsample audio before upload

Uncompressed 48 kHz stereo 16-bit PCM WAV uses about 192 KB/s, or 11.5 MB per minute. A three-minute clip can therefore exceed a 25 MB serverless request limit.

Convert the browser `AudioBuffer` to mono 16-bit PCM WAV and choose the highest standard sample rate that fits the payload budget:

```typescript
export function selectAdaptiveUploadSampleRate(
  durationSec: number,
  sourceSampleRate: number,
  maxBytes = 23_500_000,
): number {
  if (!Number.isFinite(durationSec) || durationSec <= 0) {
    throw new RangeError("durationSec must be a positive finite number");
  }
  if (!Number.isFinite(sourceSampleRate) || sourceSampleRate <= 0) {
    throw new RangeError("sourceSampleRate must be a positive finite number");
  }
  if (!Number.isFinite(maxBytes) || maxBytes <= 44) {
    throw new RangeError("maxBytes must be greater than the WAV header size");
  }
  const maxRate = Math.floor((maxBytes - 44) / (2 * durationSec));
  for (const rate of [44100, 32000, 22050, 16000, 12000]) {
    if (rate <= sourceSampleRate && rate <= maxRate) return rate;
  }
  if (maxRate < 8000) {
    throw new RangeError("duration is too long for the upload budget even at 8 kHz");
  }
  return Math.min(sourceSampleRate, maxRate);
}
```

Invalid durations or source rates are rejected. If even 8 kHz cannot fit the byte budget, the function throws rather than returning a rate that exceeds the limit.

The article reports practical outputs of 1.32 MB for a 30-second preview at 22,050 Hz mono, 15.9 MB for three minutes at 44,100 Hz, and 23.0 MB for 12 minutes at 16,000 Hz.

## 4. Derive duration from the file, not the form

A client-reported `durationSec` can be spoofed for free-preview limits or per-minute billing. Parse the RIFF/WAVE `fmt ` and `data` chunks, obtain `byteRate` and `dataSize`, and compute `dataSize / byteRate`.

Use the detected duration to reject oversized free previews, reject untrusted remote `audioUrl` values, and bill using the greater of declared and detected duration.

## 5. Avoid the SQLite multi-row UPDATE trap

An in-memory rate limiter resets on cold starts and does not enforce a global cap across isolates. A Cloudflare D1 table can provide persistent counters, but a single `UPDATE` with correlated subqueries may evaluate rows sequentially and flip a predicate before other rows are updated.

For SQLite 3.35+ and D1, evaluate the caps once in a materialized CTE before mutating rows:

```sql
WITH gate AS MATERIALIZED (
  SELECT 1 AS ok
  WHERE (SELECT used_count FROM free_preview_usage
         WHERE day_utc = ? AND subject_key = 'global:daily') < ?
    AND (SELECT used_count FROM free_preview_usage
         WHERE day_utc = ? AND subject_key = ?) < ?
    AND (? IS NULL OR (SELECT used_count FROM free_preview_usage
         WHERE day_utc = ? AND subject_key = ?) < ?)
)
UPDATE free_preview_usage
SET used_count = used_count + 1, updated_at = unixepoch()
WHERE day_utc = ? AND subject_key IN ('global:daily', ?, ?)
  AND EXISTS (SELECT 1 FROM gate);
```

## Limits

Browser-local remuxing does not make the entire workflow serverless: stem separation may still upload compact audio to a model endpoint. Test the exported file for playback, duration, and stream mapping, and benchmark single-thread processing for heavier media workloads.

## References

- [RSS article: zero-upload browser audio cleanup and remuxing](https://dev.to/jieying_dev/zero-upload-video-audio-cleanup-in-the-browser-single-thread-ffmpegwasm-cv-copy-without-3p3h)
- [npm package: @ffmpeg/core](https://www.npmjs.com/package/@ffmpeg/core)
- [FFmpeg.wasm repository](https://github.com/ffmpegwasm/ffmpeg.wasm)

---
title: Replacing Google Cloud TTS Long Audio Synthesis Before the Jan 2027 Shutdown
diataxis: How-to Guide
domain: AI-LLM
topic: Voice-Assistants
source: DEV.to Tech News
source_url: https://dev.to/tokenlean/google-cloud-tts-long-audio-synthesis-shuts-down-jan-28-a-byte-safe-chunker-and-stitcher-to-3eja
date: 2026-12-20
keywords:
- knowledge-base
- Voice-Assistants
- AI-LLM
- how-to
---
# Replacing Google Cloud TTS Long Audio Synthesis Before the Jan 2027 Shutdown

**Deadline: January 28, 2027.** Google deprecated Cloud TTS Long Audio Synthesis (`projects.locations:synthesizeLongAudio`, v1 and v1beta1) on November 25, 2026 (announced in the release notes on December 9); after shutdown, every request fails with **HTTP 404**. Verified against the official Cloud Text-to-Speech release notes. Google's migration advice is client-side chunking: split text under the 5,000-byte per-request limit, synthesize each chunk via `text:synthesize` or `StreamingSynthesize`, concatenate. No drop-in replacement is named — the one-shot "give it a book chapter, get a file in a bucket" behavior is what you must rebuild.

![Chunk-synthesize-stitch pipeline](gcloud-tts-longaudio-migration-pipeline.svg)

## What changes

| Item | Detail |
|---|---|
| Method | `projects.locations:synthesizeLongAudio` (v1 and v1beta1) |
| Deprecated | November 25, 2026 (release notes, December 9) |
| Shutdown | January 28, 2027 — requests fail with HTTP 404 |
| Old capability | async job, up to 1,000,000 bytes input, output written to a Cloud Storage bucket |
| Migration path | chunk on sentence/paragraph boundaries under 5,000 bytes per request, call `text:synthesize` or `StreamingSynthesize`, concatenate; Gemini-TTS for supported workloads |

## Step 1: find every caller

```bash
grep -rniE "synthesizeLongAudio|synthesize_long_audio|SynthesizeLongAudio|TextToSpeechLongAudioSynthesize" . \
  --include="*.py" --include="*.ts" --include="*.js" --include="*.go" --include="*.java" \
  --include="*.yaml" --include="*.json" --exclude-dir=node_modules --exclude-dir=.git
```

Also audit Cloud Scheduler jobs, Cloud Functions, and any n8n/Zapier step posting to the `synthesizeLongAudio` URL.

## Step 2: chunk by bytes, not characters

The 5,000-byte limit counts **UTF-8 bytes** — one accented letter or Japanese character is 2–3 bytes, so a character count lets oversized chunks through. This splitter breaks on sentence ends and never exceeds the byte budget (the 500-byte margin under the limit leaves room for SSML tags, which also count toward request size):

```python
# chunker.py - split text into <= max_bytes pieces on sentence boundaries
import re

def chunk(text: str, max_bytes: int = 4500) -> list[str]:
    sentences = re.split(r"(?<=[.!?。！？])\s+", text.strip())
    out, cur = [], ""
    for s in sentences:
        # a single sentence longer than the budget: hard-split on bytes
        while len(s.encode("utf-8")) > max_bytes:
            cut = s.encode("utf-8")[:max_bytes].decode("utf-8", "ignore")
            out.append(cut)
            s = s[len(cut):]
        if len((cur + " " + s).encode("utf-8")) > max_bytes and cur:
            out.append(cur)
            cur = s
        else:
            cur = (cur + " " + s).strip()
    if cur:
        out.append(cur)
    return out
```

## Step 3: synthesize in parallel and stitch

Synthesize chunks with a small thread pool, preserve order, and join with ffmpeg's concat demuxer (`-c copy` = no re-encode, no quality loss):

```python
# longaudio.py
import os, subprocess, tempfile, requests
from concurrent.futures import ThreadPoolExecutor
from chunker import chunk

def tts_one(text: str, path: str) -> str:
    r = requests.post("https://api.fish.audio/v1/tts",
        headers={"Authorization": f"Bearer {os.environ['FISH_API_KEY']}",
                 "Content-Type": "application/json",
                 "model": os.environ.get("FISH_MODEL", "s3-pro")},
        json={"text": text, "language": "en", "format": "mp3"}, timeout=120)
    r.raise_for_status()
    open(path, "wb").write(r.content)
    return path

def render(text: str, out: str) -> None:
    tmp = tempfile.mkdtemp()
    parts = chunk(text)
    paths = [os.path.join(tmp, f"{i:04d}.mp3") for i in range(len(parts))]
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(tts_one, parts, paths))
    lst = os.path.join(tmp, "list.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in paths))
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst,
                    "-c", "copy", out], check=True)
```

Swap `tts_one` for a Google `text:synthesize` call to stay on Google — the chunker and stitcher don't change. **Keep voice and model identical across chunks or the listener hears a seam.**

## Step 4: test and listen at the joins

Run on your longest real document, then listen at chunk joins: good joins sound like a paragraph break; bad ones cut mid-thought or change loudness. (Fish Audio's `s3-pro-free` model gives a free fair-use test of the same pipeline.)

## Decision table

| Your situation | Do this before Jan 28 |
|---|---|
| Few long jobs, you like your Google voice | Chunk and call `text:synthesize`; keep the stitcher |
| Needs expressive or Gemini voices | Evaluate Gemini-TTS; check input/output limits first |
| Batch narration, many files | Parallel chunk pipeline; test a second vendor |
| Non-English text | Budget by **bytes, not characters** — costs and limits are per byte |

Cost reference: Fish Audio S3 Pro lists $15 per million UTF-8 bytes (~12 hours of English speech); a 300,000-byte chapter set is ~$4.50. Price your current Google voice tier for the same bytes before comparing.

## Generalization

This pattern generalizes to **any API retirement with a per-request size cap**: grep-audit callers → byte-safe boundary chunker → parallel per-chunk calls → lossless stitch. The next endpoint retirement becomes a one-function change in `tts_one`.

## References

- [Byte-safe chunker and stitcher for the TTS shutdown — DEV.to original](https://dev.to/tokenlean/google-cloud-tts-long-audio-synthesis-shuts-down-jan-28-a-byte-safe-chunker-and-stitcher-to-3eja)
- [Cloud Text-to-Speech release notes, December 9, 2026](https://docs.cloud.google.com/text-to-speech/docs/release-notes)
- [Long Audio Synthesis quickstart (to be retired)](https://docs.cloud.google.com/text-to-speech/docs/create-audio-text-long-audio-synthesis)
- [Fish Audio pricing and rate limits](https://docs.fish.audio/developer-guide/models-pricing/pricing-and-rate-limits)

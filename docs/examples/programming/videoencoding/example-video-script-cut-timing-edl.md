---
title: Check Video Script Timing Per Cut and Export an EDL
diataxis: Example
domain: programming
topic: video-encoding
source: DEV.to Tech News
source_url: https://dev.to/bbt-ko/claudega-sseo-jun-yeongsang-daebon-geulja-suneun-majneunde-wae-osfoundry-keos-riseuteue-neoheumyeon-sigani-neomcilgga-3iha
date: '2026-12-26'
keywords:
- knowledge-base
- video-encoding
- programming
- examples
---
# Check Video Script Timing Per Cut and Export an EDL

A whole-video word count can hide per-cut overruns. The source example has 162 words, which is 74.8 seconds at 130 words per minute and appears to fit a 75-second video, yet five of ten cuts exceed their allocated time.

## Per-cut narration check

```python
PAUSE = 0.5

def needs(line, words_per_minute=130):
    return len(line.split()) / words_per_minute * 60 + PAUSE
```

A local calculation confirmed that 19 words produce 9.269 seconds, rounded to the article's 9.3 seconds. If a cut's `needs` value exceeds its duration, shorten the narration, move part of it to a neighboring cut with spare time, or lengthen the action shot.

The function uses whitespace-delimited words. The article explicitly cautions that this is not directly suitable for Korean tokenization; calibrate the rate with a real reading test for the target language.

## EDL example

```text
004  SHOT04   V     C        00:00:01:00 00:00:09:00 00:00:15:00 00:00:23:00
* FROM CLIP NAME: 04-elbows.mp4
```

The source timecodes identify the source segment, and the record timecodes identify its position in the finished timeline. Integer-second planning avoids frame-rounding surprises; fractional timing still needs timeline inspection.

## OTIO CMX3600 constraints

The official OpenTimelineIO CMX3600 adapter documentation confirms that EDL does not carry rate metadata. `read_from_string()` defaults to `rate=24`; specify another rate explicitly when needed, such as `rate=30`.

The adapter supports a single video track, audio tracks/clips, gaps, markers, transitions, linear speed effects, and color decision lists. It does not support multiple video tracks, nesting, audio/video effects, or fancy speed effects. Supported writing styles include Avid, Nucoda, and Premiere.

The article's 24/25 fps fractional-second experiment found errors up to 0.20 and 0.16 seconds respectively; that experiment was limited to its small parser and was not verified against every editor.

## References

- [DEV.to RSS article: per-cut video script timing and EDL](https://dev.to/bbt-ko/claudega-sseo-jun-yeongsang-daebon-geulja-suneun-majneunde-wae-osfoundry-keos-riseuteue-neoheumyeon-sigani-neomcilgga-3iha)
- [OpenTimelineIO CMX3600 EDL adapter](https://github.com/OpenTimelineIO/otio-cmx3600-adapter)

---
title: 'FFmpeg virtualbass: preserve the LFE channel when downmixing to stereo'
diataxis: How-to Guide
domain: programming
topic: video-encoding
source: DEV.to Tech News
source_url: https://dev.to/aivideogt/ffmpeg-virtualbass-puts-everything-in-a-new-lfe-channel-so-a-stereo-export-drops-it-and-lower-43pn
date: '2026-12-27'
keywords:
- knowledge-base
- video-encoding
- programming
- how-to
---
# FFmpeg virtualbass: preserve the LFE channel when downmixing to stereo

The source article reports that `virtualbass` leaves the front-left and front-right channels unchanged and adds the generated signal to a new LFE channel. A conventional stereo downmix can therefore discard the effect. The article's dB measurements are specific to its FFmpeg 9.1/Windows test setup; they are not universal guarantees.

The filter options were checked locally with `ffmpeg -h filter=virtualbass`: `cutoff` ranges from 100 to 500 Hz (default 250), and `strength` ranges from 0.5 to 3 (default 3).

![virtualbass channel flow and explicit LFE fold-in](ffmpeg-virtualbass-lfe-downmix.svg)

## Procedure

1. Inspect the input channel layout and choose a strength. For a 2.1 input, explicitly fold the LFE channel back into both front channels:

   ```bash
   ffmpeg -i in.mp4 \
     -af "virtualbass=strength=1.5,pan=stereo|FL=FL+0.5*LFE|FR=FR+0.5*LFE,alimiter=limit=0.97:level=0" \
     -c:v copy out.mp4
   ```

   The article also offers the `aresample` alternative:

   ```bash
   ffmpeg -i in.mp4 \
     -af "virtualbass=strength=1.5,aresample=ochl=stereo:lfe_mix_level=1" \
     -c:v copy out.mp4
   ```

2. Check that the output actually contains the intended channels and that the added signal did not clip:

   ```bash
   ffprobe -v error -show_entries stream=channels,channel_layout \
     -of default=noprint_wrappers=1 out.mp4
   ffmpeg -i out.mp4 -af astats=metadata=1:reset=0 -f null -
   ```

3. Compare the result with a default stereo downmix. If the front channels are identical to the input and the LFE channel is absent, the effect was dropped rather than audibly applied.

## Verification and limits

The explicit `pan` command was executed locally on a generated stereo 60 Hz tone with the limiter enabled; FFmpeg completed successfully and produced a two-channel WAV. The article's claims that lower `strength` values produce more harmonics should be measured on your own input rather than assumed.

## References

- [Original DEV.to article on virtualbass channel behavior](https://dev.to/aivideogt/ffmpeg-virtualbass-puts-everything-in-a-new-lfe-channel-so-a-stereo-export-drops-it-and-lower-43pn)
- [FFmpeg filter documentation — virtualbass](https://ffmpeg.org/ffmpeg-filters.html#virtualbass)
- [FFmpeg filter documentation — pan](https://ffmpeg.org/ffmpeg-filters.html#pan)

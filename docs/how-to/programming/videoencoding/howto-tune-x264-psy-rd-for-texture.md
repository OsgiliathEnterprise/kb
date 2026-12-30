---
title: Tune x264 psy-rd When Fine Texture Matters
diataxis: How-to Guide
domain: programming
topic: video-encoding
source: DEV.to Tech News
source_url: https://dev.to/aivideogt/x264-psy-rd-measured-turning-it-off-saved-7-and-psnr-and-ssim-didnt-notice-but-less-texture-50m2
date: '2026-12-30'
keywords:
- knowledge-base
- video-encoding
- programming
- how-to
---
# Tune x264 psy-rd When Fine Texture Matters

x264's `psy-rd` (psychovisual rate-distortion) spends bits on grain and fine texture even when a smoother block would score better on a mathematical metric. It defaults to `1.0:0.0`; `-tune psnr` and `-tune ssim` reduce it.

## Procedure

1. Keep a lossless reference and encode the same clip with `-c:v libx264 -preset medium -crf 23` plus the setting being tested.
2. Compare file size, PSNR, SSIM, VMAF, and a high-frequency detail proxy. Also inspect frames visually; metric scores do not capture perceived texture.
3. For normal viewing, leave `psy-rd` at its default. Use `-tune psnr` or `-tune ssim` only when the output is intended to be scored by that metric.
4. If visible grain is smeared, try a small `psy-trellis` value before raising `psy-rd`.

Example command:

```bash
ffmpeg -i in.mp4 -c:v libx264 -preset medium -crf 23 -psy-rd 1.0:0.15 -c:a copy out.mp4
```

Here the first value is `psy-rd` strength and the second is `psy-trellis`.

## Published measurements

The author tested FFmpeg 9.1 with libx264 on Windows using a five-second, 1080p24 clip stored lossless as FFV1:

| Setting | Size | PSNR-Y | SSIM-Y | VMAF | Detail kept |
| --- | ---: | ---: | ---: | ---: | ---: |
| `-psy-rd 0:0` | 1,781,958 B | 33.47 | 0.9731 | 81.16 | 93.5% |
| Default `1.0:0` | 1,920,258 B | 33.47 | 0.9730 | 81.33 | 94.9% |
| `-psy-rd 2.0:0` | 1,995,611 B | 33.46 | 0.9728 | 81.36 | 95.2% |
| `-psy-rd 1.0:0.15` | 1,966,480 B | 33.46 | 0.9731 | 81.68 | 96.1% |
| `-tune psnr` | 1,586,826 B | 33.47 | 0.9715 | 81.78 | 91.7% |

Setting `psy-rd` to zero made the file 7.2% smaller with essentially unchanged PSNR and SSIM, but retained less fine detail. Raising it to 2.0 cost 3.9% more bytes for a small detail gain. `psy-trellis` produced the highest detail retention in this test while using fewer bytes than `psy-rd 2.0`.

## Interpretation limits

These are same-CRF comparisons from one short clip, not a universal ranking. File sizes differed by up to 26%, and the author's Laplacian-based “detail kept” measure cannot distinguish real texture from added noise. Reproduce the experiment on representative footage before changing production settings. The command and measurements are source-based and were not executed during this KB run.

## References

- [DEV.to article: x264 psy-rd measured](https://dev.to/aivideogt/x264-psy-rd-measured-turning-it-off-saved-7-and-psnr-and-ssim-didnt-notice-but-less-texture-50m2)

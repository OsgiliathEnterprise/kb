---
title: FFmpeg Telecine and Inverse Telecine with fieldmatch and decimate
diataxis: How-to Guide
domain: programming
topic: video-encoding
source: DEV.to Tech News
source_url: https://dev.to/aivideogt/ffmpeg-telecine-and-back-detelecine-got-145-of-192-frames-right-fieldmatch-plus-decimate-got-all-2l6d
date: '2026-12-29'
keywords:
- knowledge-base
- video-encoding
- programming
- how-to
---
# FFmpeg Telecine and Inverse Telecine with fieldmatch and decimate

Telecine converts 24 fps film to 30 fps interlaced video with a 3:2 pulldown: four film frames become five video frames, with some fields repeated. For inverse telecine, the article reports that `fieldmatch,decimate` recovered every source frame in its test, while FFmpeg's fixed-pattern `detelecine` filter did not.

## Commands

Create a 24p to 30i 3:2 pulldown, coded as interlaced:

```bash
ffmpeg -i in.mp4 -vf "telecine=pattern=23" -c:v libx264 -crf 20 -flags +ildct+ilme -x264-params tff=1 -c:a copy telecined.mp4
```

Try to recover the original 24 fps frames:

```bash
ffmpeg -i telecined.mp4 -vf "fieldmatch,decimate" -c:v libx264 -crf 20 -c:a copy restored.mp4
```

The article used `telecine=pattern=23`, libx264 CRF 20, video only, FFmpeg 9.1 on Windows, and `-f framemd5` hashes compared with the source frames. “Exact” meant bit-identical frames in the original order.

## Reported results

The test clip was eight seconds, 1920x1080, 24 fps, and 192 frames.

| Chain | Frames out | Exact source frames | Notes |
|---|---:|---:|---|
| `telecine=pattern=23` | 240 | 144 | 3 clean, 2 mixed-field frames in every 5 |
| `fps=30` comparison | 240 | 240 | 48 frames are repeats of the one before |
| `telecine,detelecine` default | 192 | 144 | 16 frames repeat the one before |
| Best of six `detelecine` settings (`first_field=t`) | 192 | 145 | Other settings produced 50–139 exact frames |
| `telecine,fieldmatch,decimate` | 192 | 192 | Identical to the source, in order |

`idet` reported 236 of the 240 telecined frames as TFF interlaced and four as progressive, even though three in every five were clean progressive frames. On the `fps=30` file, it reported all 240 as progressive.

## Caveats and choices

- `detelecine` assumes a known fixed pulldown pattern and phase. The tested `first_field` and `start_frame` settings never restored all frames; real footage with edits can break the pattern further.
- `fieldmatch` pairs fields belonging to the same film frame, leaving one duplicate in every five frames for `decimate` to drop. This picture-based approach is the chain to try for inverse telecine.
- Do not deinterlace telecined video with `yadif` or `bwdif` merely because `idet` labels it interlaced: that can soften clean progressive frames while leaving judder.
- If only a 30 fps progressive file is needed, `fps=30` is simpler and smaller in the article's test (7.9 MB versus 11.3 MB for telecine). Telecine is useful when the delivery must be interlaced.
- The experiment used one clip created with FFmpeg's own `telecine` filter, so the pattern was perfect. Real broadcast or DVD material can switch patterns at edits; `fieldmatch,decimate` handles that better in principle, but the author did not test that case.

These are the article's reported measurements, not a guarantee for every source or encoder.

## References

- [DEV.to: FFmpeg telecine and back: detelecine versus fieldmatch plus decimate](https://dev.to/aivideogt/ffmpeg-telecine-and-back-detelecine-got-145-of-192-frames-right-fieldmatch-plus-decimate-got-all-2l6d)
- [AI Video GT frame rate converter mentioned by the author](https://aivideogt.com/tools/frame-rate-converter)

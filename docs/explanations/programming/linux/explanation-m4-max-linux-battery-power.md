---
title: 'M4 Max on Linux: Where the Battery-Power Gains Come From'
diataxis: Explanation
domain: programming
topic: linux
source: HackerNews
source_url: https://axxzywastaken.github.io/aurora-feed/
date: 2026-12-28
keywords:
- knowledge-base
- linux
- programming
- explanations
---
# M4 Max Linux power measurements

The Aurora Feed report describes 18 battery-related fixes and reports 32–64% lower power draw depending on workload. It is a collection of source-reported measurements and kernel/compositor changes, not a reproducible benchmark suite in this note.

## Reported results

At a dim screen brightness (`bl=30`), the article lists full-battery estimates including:

| Workload | Before | After | Change |
|---|---:|---:|---:|
| Static idle | 28.5 h | 41.9 h | 32% less power |
| Light desktop use | 18.1 h | 32.7 h | 45% less power |
| Windowed 1080p60 video | 11.3 h | 31.6 h | 64% less power |
| Browser 1080p60 video | 11.7 h | 28.0 h | 58% less power |
| Continuous 120 fps scrolling | 6.4 h | 17.5 h | 63% less power |

The article says peak 3D performance was unchanged (`glmark2` 4962, 0% frame-rate loss).

## Where the savings come from

- **Display hardware:** static frames can use 24 Hz hardware replay, windowed video can use `plane[45]` NV12 hardware underlay, and an empty HDMI port can gate the DP2HDMI rail. Windowed-video GPU wake-ups were reported falling from 242 to 0.6 per second.
- **Idle hardware:** PCIe/NVMe fabric auto-gating, eight unused power domains, SD-card reader suspend, and speaker-amplifier shutdown reduce background draw.
- **GPU and window manager:** a Hyprland blur fix reduced compositor passes from nine to one per frame; continuous/graded CLPC effort and idle GPU voltage scaling reduce light-load power.
- **CPU and background apps:** efficient-core steering, cancellation of stale DVFS timers, and fewer idle daemon wake-ups let big cores sleep.

The report also describes porting 21 fixes to Linux 7.4 with Mesa and Hyprland updates. Treat the exact wattages and runtime estimates as workload- and configuration-specific; screen brightness and battery model materially affect the results.

## References

- [Original Aurora Feed report and measurements](https://axxzywastaken.github.io/aurora-feed/)
- [Related Linux 7.4 note](explanation-asahi-linux-7-4-i2s-and-video-pipeline.md)

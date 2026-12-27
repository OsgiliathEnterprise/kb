---
title: 'Asahi Linux 7.4: I2S Clock-Edge Bug and Hardware Video Pipeline'
diataxis: Explanation
domain: programming
topic: linux
source: HackerNews
source_url: https://asahilinux.org/2026/12/progress-report-7-4/
date: '2026-12-27'
keywords:
- knowledge-base
- linux
- programming
- explanations
---
# Asahi Linux 7.4: I2S and Video Pipeline Findings

The Asahi Linux progress report contains two useful kernel/hardware case studies: a polarity-specific I2S driver bug exposed at a higher sample rate, and a hardware video pipeline that offloads scaling and colour conversion without losing all the power savings of hardware decoding.

## I2S polarity bug at 96 kHz

Asahi previously enabled speaker playback up to 96 kHz and headset-jack playback up to 192 kHz to reduce resampling and latency. At 96 kHz, some M1 MacBook Air and MacBook Pro systems crashed in `speakersafetyd` after receiving corrupted voltage/current sensing frames.

I2S uses a bit clock (`BCLK`) and frame clock (`FCLK`). With normal polarity, transmission is latched on the falling edge and sampled on the following rising edge; inverted polarity reverses that relationship. The TAS2764 driver did not correctly configure these settings for inverted `BCLK`, while the TAS2770 configured reception correctly but left transmission on its default edge. On affected platforms, receive and transmit therefore used the same clock edge.

Lower sample rates masked the problem. At 96 kHz, transmitted sense frames filled with ones and `speakersafetyd` panicked. A TAS2770 transmit-edge fix was merged upstream for Linux 7.4 and had shipped in Asahi's downstream kernel since 7.3.7.

The general lesson is to test clock polarity and sample-rate corners explicitly rather than assuming a driver works because one configuration happens to work.

## Hardware video processing pipeline

Apple's AVD decoder returns a framebuffer but does not perform every later display transformation. A typical pipeline may require:

1. scaling to the display or window dimensions;
2. conversion from NV12/semiplanar YCbCr to 10-bit RGB;
3. remapping video-range BT.601 colour to full-range BT.2020;
4. remapping the BT.1886 transfer function to PQ for HDR.

DCP can perform some conversions for direct scanout, but overlays such as cursors, player HUDs, and drop shadows can disable direct scanout. GPU fallback works more generally but can erase the power benefit of hardware decoding. Asahi's MSR driver integrates the Media Scaler and Rotator through V4L2 and the VAAPI Video Processing Pipeline API so VAAPI-aware applications can select fixed-function hardware for these stages.

![AVD, MSR, DCP, and VAAPI video processing stages](asahi-linux-7-4-video-pipeline.svg)

## References

- [Asahi Linux progress report: Linux 7.4](https://asahilinux.org/2026/12/progress-report-7-4/)

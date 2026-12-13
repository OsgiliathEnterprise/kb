---
title: 'How Ultra-Wideband Works: 2 ns Pulses, the Fourier Tradeoff, and Why Short
  Waves Beat Multipath'
diataxis: Explanation
domain: cloud-infrastructure
topic: networking
source: HackerNews
source_url: https://awill.co/uwb-pt1
date: 2026-12-10
keywords:
- knowledge-base
- networking
- cloud-infrastructure
- explanations
---
# How Ultra-Wideband Works: 2 ns Pulses, the Fourier Tradeoff, and Why Short Waves Beat Multipath

![Time-domain pulse vs frequency-domain bandwidth](explanation-ultra-wideband-pulse-physics.svg)

## The problem a pure tone cannot solve

Ranging needs to know *when* a pulse arrived. A single 8 GHz sine is useless for
this: every wiggle is identical, so a receiver cannot tell whether it locked onto
the start, middle or end of the wave — **1 ns of timing ambiguity ≈ 30 cm of
distance error**. Adding a second nearby frequency (e.g. 8.3 GHz) creates an
*envelope*: constructive and destructive interference make the amplitude rise and
fall, giving the pulse a recognizable "fish" shape the receiver can time-align.

## The central law: time × bandwidth = constant

- The gap between the component frequencies is the **bandwidth**. 8 + 8.3 GHz ⇒
  300 MHz ⇒ one pulse every ~3.33 ns (`k = time × bandwidth`).
- Conversely, **clipping** a wave in time broadens its spectrum: a pure 8 GHz tone
  cut to a 2 ns window no longer occupies 8 GHz alone — its Fourier transform spreads
  to ~443 MHz (half-power width 7.78–8.22 GHz), because cancelling the wave outside
  the 2 ns window requires additional frequencies. Frequencies are rates of
  repetition defined over all time; you cannot ask one to switch on and off.
- Pulse duration is measured at **half height** (like half-power bandwidth): a smooth
  pulse fades in and out and never truly stops, so without a reference level there is
  no start or end.

## The actual UWB waveform (channel 9)

UWB channel 9: carrier **7.9872 GHz**, bandwidth **499.2 MHz** ⇒ pulse length
`Tp = 1/499.2 MHz ≈ 2.003 ns` (half-height; full shape ~4 ns). Building it
intuitively: add a 7.75 GHz and an 8.25 GHz component (500 MHz apart ⇒ 2 ns
envelope), then add many frequencies across 7–9 GHz to cancel everything outside
one 2 ns slot. The real transmitted shape (a gated sine-carrier approximation used
by chipmakers such as the Qorvo DWM3000) ramps on and off smoothly — an abrupt
switch would smear energy far outside the spectral mask. Physics leaves faint
ringing after the main lobe until the signal drops below the noise floor (~10 ns).

## How the receiver copes

Reading the raw RF wave would need ~16 billion samples/s (2 samples per cycle at
8 GHz) and the pulse is often *below* the noise floor (found via a matched filter).
Instead the receiver computes the pulse **envelope**: 250 MHz baseband sampled twice
per cycle ⇒ **500 Ms/s**, billions-of-times slower to process. Each pulse can be
inverted (multiply by −1), so the receiver reads each as ±1 — one building block of
UWB data encoding (later posts cover the DL-TDoA protocol).

## Why "ultra wide" is the point

1. **Speed**: wide bandwidth ⇒ short pulses ⇒ pulses can be sent much faster than
   narrowband signals.
2. **Multipath rejection**: at 100 MHz, a reflected copy overlaps the direct path
   for a long time, corrupting arrival timing; with a 500 MHz/2 ns pulse the
   receiver only listens for ~60 cm worth of propagation, so even a 1.5 ns-delayed
   reflection separates cleanly from the direct path. This is what makes
   sub-decimetre ranging (AirTags, positioning systems) possible indoors.

## Intuition summary

UWB is "ultra wide" *because* it is ultra short: the 2 ns pulse and the 499.2 MHz
bandwidth are two views of the same object, related by the Fourier transform.
Trade time for frequency and you get fast, timing-precise, multipath-robust radio.

## References

- Original post: [ultra-wideband (uwb) pt. 1 — how it works (awill.co)](https://awill.co/uwb-pt1)
- Fourier intuition: [BetterExplained — An Interactive Guide To The Fourier Transform](https://betterexplained.com/articles/an-interactive-guide-to-the-fourier-transform/)
- Example chip datasheet: [Qorvo DWM3000](https://www.qorvo.com/products/p/DWM3000)
- Related: [[explanation-icmp-ping-limitations-availability]], [[howto-run-public-ntp-pool-node-chrony]]

---
title: 'Cardmark: A 39-Line WebAssembly Phone Benchmark and What 2,000+ Real Runs
  Showed'
diataxis: Example
domain: developer-tools-practices
topic: browser-internals
source: DEV.to Tech News
source_url: https://dev.to/danilor/i-built-a-39-line-webassembly-phone-benchmark-and-collected-2000-real-runs-here-is-what-1lff
date: 2026-12-04
keywords:
- knowledge-base
- browser-internals
- developer-tools-practices
- examples
---
# Cardmark: A 39-Line WebAssembly Phone Benchmark and What 2,000+ Real Runs Showed

**Goal:** Measure smartphone CPU speed in a unit anyone can picture — how many 52-card poker decks your phone can shuffle per second — inside the browser, with no app install, no sign-up, and zero tracking. The result is [Cardmark](https://cardmark.net/), a 1-second benchmark built on WebAssembly + Web Workers, whose design this note dissects, plus four findings from 2,000+ anonymous runs across 195 smartphone models (31 billion decks shuffled).

![Cardmark WASM benchmark pipeline](example-cardmark-wasm-benchmark-pipeline.svg)

## The 39-line kernel: five design decisions that make a browser workload honest

The kernel is small on purpose, but every line exists to close a specific hole in cross-browser measurement:

1. **Unbiased Fisher–Yates shuffle** on a 52-card array (`0..51`). The workload is a tight 32-bit integer loop — comparable across ARM64, Apple Silicon, and x86, unlike floating-point-heavy workloads that hit different JIT/simd paths per engine.
2. **Zero modulo bias via rejection sampling.** `rand() % 52` biases low values; instead the kernel uses a rejection threshold: `uint32_t threshold = (0u - bound) % bound`. Discard draws above the threshold and retry. This keeps the shuffle statistically clean *and* makes the loop shape identical on every device.
3. **Deterministic PRNG: xoshiro128\*\*** (Blackman & Vigna). `Math.random()` differs between browsers, which would corrupt cross-device comparisons. Every worker runs the same seeded xoshiro128\*\*, producing bit-identical streams on every device — so a slow run is a slow CPU, not a different random sequence.
4. **Anti-dead-code-elimination (DCE) guards.** A JIT can delete a shuffle whose result nobody reads. Two counters stop that: an **FNV-1a hash** over 5 fixed card slots after *every* deck, plus a **52-bit bitmask** verified every 1,024 decks confirming all 52 distinct cards are present. The compiler must keep the real work alive.
5. **Best-of-3×1s runs after warm-up**, with all UI animations paused so the compositor doesn't steal CPU cycles from the workers.

## Fanning out: Web Workers per core

Multi-core mode spawns one worker per available core and aggregates deck counts. Browser thread caps matter here: published figures put the practical Web Worker/thread limits around **15–18 threads in Safari** and **20–25 in Firefox**, which is part of why scaling ratios differ by platform even when raw core count suggests otherwise (see finding 1).

## Four findings from 2,000+ real-world runs

### 1. Apple wins single-core; Android nearly doubles it in multi-core

| Metric | Leader | Value |
| --- | --- | --- |
| Single-core #1 | iPhone 18 Pro Max | 10.33M decks/s |
| Single-core #2 | iPhone 18 Pro | 10.27M decks/s |
| Single-core (Android) | Galaxy Z Fold8 Ultra / S26 Ultra | 9.45M / 9.27M |
| Multi-core (iPhone, all generations) | — | caps at **2.6×–2.8×** single-core (~28M total) |
| Multi-core (Snapdragon 8 Elite / Gen 5) | Galaxy S26 Ultra | **5.0×–6.1×** scaling → **48.57M decks/s** |

The iPhone multi-core cap is consistent with worker/thread limits and core allocation policies rather than raw silicon — the single-core lead doesn't survive fan-out.

### 2. Custom Oryon cores vs standard ARM on tight 32-bit WASM loops

Standard-ARM-design chips cluster tightly on this workload: Galaxy S24 Ultra (Snapdragon 8 Gen 3, 50 runs) **13.4M**, Pixel 11 Pro (Tensor, 24 runs) **15.1M**, Oppo Find X9 Pro (Dimensity 9500, 5 runs) **13.6M**. Qualcomm's custom **Oryon** cores jump more than 3× higher: **43.2M** on S25 Ultra, **47.3M** on S26 Ultra — a reminder that tight integer loops expose microarchitectural differences that general-purpose benchmarks smooth over.

### 3. Same phone, different browser = up to 22–33% speed gap

Because the benchmark runs in everyday mobile browsers, it measures engine differences on *identical* hardware:

- Galaxy Z Fold7: Samsung Internet beats Chrome by **+22%** (41.1M vs 33.6M).
- Galaxy S25: Samsung Internet beats Chrome by **+16%** (46.2M vs 39.9M).
- The in-app Google App browser is the slowest overall — up to **33% below** Chrome on iPhone 16.

### 4. Up to 40% real-world spread on the exact same model

Across 10+ runs per popular model, healthy vs throttled units of the *same* phone differ by **32–40%** (Galaxy S25 Ultra: 47.7M down to 28.6M; Pixel 9a drops 40%; iPhone 17 Pro drops 32%). This is why a single benchmark number per model is misleading — the author added a 1-second "CPU Health Report" comparing your unit against the real-world average for your exact model, with per-core breakdown and throttling flags.

## Reusable takeaways for anyone building browser benchmarks

- Make the workload **bit-identical** across devices (deterministic PRNG, no `Math.random()`).
- Prove the compiler can't delete your work (hash outputs + periodic full-state checks).
- Pause UI animation during measurement; take best-of-N after warm-up.
- Report per-browser and per-unit variance, not just per-model averages — engine differences (16–22%) and throttling spread (32–40%) are both larger than many chip-to-chip gaps.

## Project status (verified 2026-12-04)

The live site is up and running (cardmark.net; run by Adv Pro S.R.L., Trapani — the author's own company). Verified on the day:

- The published "best-of-3×1s" methodology matches the site's description ("measures three seconds in a row and keeps the best").
- Post-test diagnostic reports expose per-core speed, single-core/multi-core scaling, and health ranges — matching finding 4's CPU Health Report.
- New since the article: **Phone Battle** (Android vs Apple / brand-vs-brand team battle where every test counts for your team), a nickname-based world leaderboard with personal records, dedicated pages for model sheets (`/leaderboard/`), comparisons (`/comparisons/`), fastest browsers (`/browsers/`), and CPU health (`/phone-health/`); the site is offered in 40+ languages.

## References

- [I Built a 39-Line WebAssembly Phone Benchmark and Collected 2,000+ Real Runs: Here Is What Surprised Me](https://dev.to/danilor/i-built-a-39-line-webassembly-phone-benchmark-and-collected-2000-real-runs-here-is-what-1lff) (DEV.to, source article)
- [Cardmark — live benchmark and observatory](https://cardmark.net/)
- [Cardmark JSON API (CC BY 4.0 aggregated data)](https://cardmark.net/api/)
- [Cardmark world leaderboard & model sheets](https://cardmark.net/leaderboard/) (verified live 2026-12-04)
- Related KB note: [Running a 3DS Emulator in the Browser — WASM Recompilation, WebGL2 Uploads, and iOS Engine Bottlenecks](../../../explanations/developertoolspractices/browserinternals/explanation-wasm-3ds-emulator-browser-webgl-bottlenecks.md)

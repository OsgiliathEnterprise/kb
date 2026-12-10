---
title: 'TritFabric: A 35B Ternary MoE at 20+ tok/s on a $50 FPGA and a 2014 PC'
diataxis: Explanation
domain: ai-infrastructure
topic: hardware-acceleration
source: DEV.to Tech News
source_url: https://dev.to/flufy3d/a-35b-llm-with-no-gpu-20-toks-on-a-50-fpga-and-a-2014-pc-3pnl
date: 2026-12-10
keywords:
- knowledge-base
- hardware-acceleration
- ai-infrastructure
- explanations
---
# TritFabric: A 35B Ternary MoE at 20+ tok/s on a $50 FPGA and a 2014 PC

![TritFabric CPU/FPGA split architecture](explanation-tritfabric-ternary-35b-llm-fpga.svg)

## Overview

TritFabric is an open-source (MIT) inference engine that runs a 35-billion-parameter
ternary mixture-of-experts LLM at 20+ tokens/s **without a GPU**, on a 2014 Intel
i7-5820K desktop (6C/12T, AVX2, 32 GB DDR4-2133) plus a used Microsoft datacenter
FPGA card (FPGA 1768 / Catapult v3, Altera Arria 10 10AX115, 4.5 GiB DDR4, PCIe
Gen3 x8) that sells for about $50. The model is `AitherZeal-35B-v2-PTQ1_0-MoTE`, a
ternary MoE quantization of Qwen4-35B-A3B (23.55 GB GGUF).

## The core architectural idea: the CPU remembers, the FPGA computes

The split follows data locality rather than compute capability:

- **Host CPU** keeps everything that is *state or control*: the full Q8 KV cache,
  the recurrent state, the sparse-attention indexer with exact Top-K, and the cold
  MoE experts. Host kernels are JIT-generated with **Xbyak** and reproduce the
  llama.cpp arithmetic **bit for bit** (relative L2 error = 0 against llama.cpp as
  numerical reference).
- **FPGA** runs a single **descriptor-driven matrix core** over weights that live
  in its *own* DDR4: the hot routed experts and part of the trunk. Weights never
  cross PCIe per token — only ~6.9 MB of activations and partial sums do. This is
  the key move: the accelerator holds its own weights, so PCIe bandwidth stops
  being the decode bottleneck.
- **Sparse attention**: each layer reads ~2,048 selected tokens, so a 128K context
  costs little more than 64K.

## Measured results (medians of ≥3 runs on real hardware)

| Configuration | 64K decode | 128K decode | Cold prefill (32K) |
| --- | --- | --- | --- |
| llama.cpp baseline, same PC | 5.0 tok/s (at 32K) | not run | 35.5 min |
| TritFabric, host only | 15.30 tok/s | 15.01 tok/s | 9.05 min |
| TritFabric, host + FPGA | 20.87 tok/s | 20.44 tok/s | 5.49 min |

- 30.35 tok/s at 64K with **lossless n-gram speculation**.
- Host RAM stays under 11.8 GiB at 128K with the full Q8 KV cache kept (no sliding window).
- A 1.68 GB prefix snapshot of a 128K prompt restores in **0.78 s** (vs. 23 min cold prefill).
- 128K retrieval: 4/4 exact needles, NoLiMa 1/2.

## Honest limitations (worth studying as design lessons)

- It runs **one model**: engine, RTL and memory map are specialized end-to-end for
  this single GGUF — this is a research artifact, not a general engine.
- Windows only.
- Cold prefill is slow (5.5 min for 32K, 23 min for 128K); prefix snapshots are the
  mitigation, shifting cost to a warm-start model.
- The FPGA is optional and adds only ~a third on decode — **most of the 4× gain
  over llama.cpp comes from the host engine** (sparse attention + better kernels),
  a useful reality-check on "attach an accelerator" thinking.
- The ~25 W FPGA figure is a Quartus power-analysis estimate, not a wall measurement;
  the card is passively cooled and needs its own fan.

## Why it matters

Three transferable patterns: (1) **weight-resident accelerators** invert the usual
host→device streaming model and make cheap PCIe real accelerators viable for LLM
decode; (2) ternary MoE quantization makes a 35B model's hot path fit in 4.5 GiB of
FPGA DDR4, an example of model format co-designed with the memory hierarchy;
(3) bit-exact kernel parity with llama.cpp gave the project a trustworthy numerical
oracle — the same verification-first discipline seen in the KB's serving-engine
notes. TritFabric ships an OpenAI-compatible local server with streaming, tool
calls and prefix cache, so coding agents (e.g. opencode) can target it directly.

## References

- DEV.to post: [A 35B LLM with no GPU: 20+ tok/s on a $50 FPGA and a 2014 PC](https://dev.to/flufy3d/a-35b-llm-with-no-gpu-20-toks-on-a-50-fpga-and-a-2014-pc-3pnl)
- Engine (MIT): [flufy3d/TritFabric on GitHub](https://github.com/flufy3d/TritFabric)
- Board support (pinout, driver, JTAG scripts, fan shroud): [MS-FPGA1768-Hardware-Lab](https://github.com/flufy3d/MS-FPGA1768-Hardware-Lab)
- Related: [[explanation-deepseek-v41-flash-single-gpu-cpu-offload-benchmark]], [[explanation-qwen-lambda-fanout-cpu-inference]], [[reference-libtt-tenstorrent-compiler-runtime]]

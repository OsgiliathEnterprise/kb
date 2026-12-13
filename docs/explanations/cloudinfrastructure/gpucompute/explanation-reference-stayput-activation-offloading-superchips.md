---
title: 'StayPut: Activation Offloading on CPU--GPU Superchips Under Write-Out, CPU
  and Read-Back Limits'
diataxis: Explanation
domain: cloud-infrastructure
topic: gpu-compute
source: 'arXiv: StayPut: Activation Offloading on CPU--GPU Superchips Under Write-Out,
  CPU (arXiv:2612.11707)'
source_url: https://arxiv.org/abs/2612.11707
date: 2026-12-08
keywords:
- knowledge-base
- gpu-compute
- cloud-infrastructure
- explanations
---
# StayPut: Activation Offloading on CPU--GPU Superchips Under Write-Out, CPU and Read-Back Limits

## Overview

CPU–GPU superchips (GH200, GB200) wire the GPU to up to 480 GB of LPDDR5X over NVLink-C2C at 450 GB/s per direction, which makes "just swap activations to host memory" look free. StayPut tests that intuition with an analytical event-driven model of three Transformers at 8K–128K tokens per micro-batch across four platforms and finds it wrong in three specific ways. The paper is a useful capacity-planning reference even if you never implement StayPut itself.

## Hardware Baseline

| Parameter | Value |
|---|---|
| Host memory on superchip | up to 480 GB LPDDR5X |
| NVLink-C2C bandwidth | 450 GB/s per direction |
| GH200 copy engines (per GPU, quad node) | ~170 GB/s |
| GB200 | shares its link across the package |
| Sequence regime modeled | 8K–128K tokens per micro-batch |

## The Three Limits

1. **Write-out limit** — the device-to-host engine must push activations out *during the forward pass*. A GH200 GPU frees all saved activations in time even solo in a quad node; a GB200 GPU, sharing its link, frees only **0.38–1.00** of them — effectively H100-on-PCIe behaviour.
2. **CPU-step limit** — with model states offloaded, the CPU Adam step lands between one step's last gradient and the next step's first forward op. Half a Grace needs **2.08 s** for Llama-13B — up to **6.1×** a GB200 GPU's backward pass. Conclusion: the GPU must keep the optimizer state of the lowest layers, ~**5.1 GB of HBM each**.
3. **Read-back limit** — a prefetched tensor needs its full size resident in HBM; streaming to compute-bound consumers avoids that residency cost.

## Technique → Effect Matrix (measured, states in HBM)

| Offloading strategy | Training fraction kept |
|---|---|
| Managed memory | 58.3–98.0% |
| Recomputation | 82.1–99.9% |
| StayPut planned offloading | **97.7–100%** (≥99.7% when the host holds the offloaded bytes, whole-layer offload included) |

Planned offloading also trains up to **4.0× longer sequences** than recomputation in this regime.

## Additional Numbers

- States offloaded on GB200: joint optimizer/activation split keeps 97.2–100%, where a split sized only for model states leaves **no HBM** for Llama-13B activations at 8K tokens; gains up to 2.8 points at small accumulation.
- Serving the CPU before the copy engines at LPDDR5X: +7.7 points (GH200), +1.6 (GB200 GPU).
- At real capacity on superchips: streaming adds ≤0.3 points; host-memory planning ≤2.0 points.

## How StayPut Decides

Size write-outs to fit inside the forward-pass window, recompute what doesn't fit, stream where streaming pays, and choose the optimizer-state split **jointly** with the activation plan (not sequentially).

## Relevance to Our Domain

Concrete counterweight to vendor "480 GB looks like GPU memory" framing for GH200/GB200 fleets: the bottleneck is directional timing, not just capacity — asymmetric between GH200 (dedicated copy engines) and GB200 (shared link). Use the numbers when sizing long-context training or deciding between activation checkpointing and offloading on superchip nodes; cite it in GPU cluster right-sizing discussions.

## References

- Paper: https://arxiv.org/abs/2612.11707 — Zhou, Gu, Feng (arXiv, Dec 2026)
- Related: cloud-infrastructure/gpu-compute cluster-utilization notes

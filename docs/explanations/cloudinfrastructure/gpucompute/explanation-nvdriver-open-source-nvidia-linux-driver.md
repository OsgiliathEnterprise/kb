---
title: 'nvdriver v0.1.0: An AI-Assisted Reverse-Engineered Open-Source NVIDIA Linux
  Kernel Driver (Project Claims)'
diataxis: Explanation
domain: cloud-infrastructure
topic: gpu-compute
source: Developpez
source_url: https://hardware.developpez.com/actu/389714/Un-developpeur-procede-a-une-ingenierie-inverse-du-pilote-Nvidia-et-publie-un-pilote-open-source-pour-le-noyau-Linux-liberant-davantage-de-performances-en-supprimant-les-limitations-logicielles-artificielles/
date: 2026-12-03
keywords:
- knowledge-base
- gpu-compute
- cloud-infrastructure
- explanations
---
# nvdriver v0.1.0: An AI-Assisted Reverse-Engineered Open-Source NVIDIA Linux Kernel Driver (Project Claims)

**nvdriver** ([github.com/QuixiAI/nvdriver](https://github.com/QuixiAI/nvdriver)), led by Eric Hartford (founder of QuixiAI), published its first public release **v0.1.0 on November 29, 2026**. It is a Linux kernel GPU driver written primarily in **Rust**, developed via AI-assisted reverse engineering, designed to replace NVIDIA's proprietary kernel module directly — while leaving the entire userspace stack (CUDA, cuDNN, NCCL, PyTorch, llama.cpp) and companion modules (`nvidia-uvm.ko`, `nvidia-modeset.ko`, `nvidia-drm.ko`) untouched. Everything below is **project-reported** from a single news source; treat numbers as claims until independently reproduced.

## Reported benchmark: Tesla V100, 8×32 GB HBM2 (256 GB total)

The developers raised the memory clock from **877.5 MHz to 1,107 MHz** (the V100S specification) on an eight-GPU Tesla V100 server:

- Measured memory bandwidth exceeded **1 To/s per GPU** — **8.33 To/s system-wide**.
- Versus NVIDIA's proprietary driver **580.178.04**: **+26.6% STREAM Triad** and **+13.2% llama.cpp prompt processing**.
- The project itself acknowledges most of the gain comes from the higher clock, not better driver efficiency: at stock memory clocks, nvdriver's bandwidth is broadly comparable to NVIDIA's software.

## Why this matters: dismantling software-defined segmentation

The stated goal is removing product segmentation enforced in software — NVIDIA started migrating its Linux kernel modules to open source with the R560 series in 2024 but **excluded Maxwell, Pascal, and Volta** (the V100 generation). Claimed features of nvdriver, spanning "Maxwell to Rubin" architectures:

- **PCIe peer-to-peer** between consumer and professional cards — directly relevant for multi-GPU local AI workloads, since direct GPU↔GPU transfers reduce dependence on system memory.
- **Resizable BAR enabled by default**.
- **Unlimited concurrent NVENC encoding sessions**.
- **GPUDirect RDMA without tier restrictions**, plus removal of some vGPU/virtualization limits.

Context for how much headroom such locks can hide: the community **GPU Unlock** project previously reported ~80% performance gains in FP16/BF16 compute on a GeForce RTX 3090 Ti purely from removing software restrictions.

## Caveats and risks

- **Validation is limited to V100 hardware on physical silicon**; other architectures and display-connected cards are unverified.
- The driver **still depends on NVIDIA's proprietary userspace libraries** — it is not a full-stack alternative.
- v0.1.0 is explicitly early; no production readiness, no published thermal data (noted by the community).
- Removing vendor-imposed limits sits in a legal/licensing gray zone; NVIDIA could respond via license terms, firmware updates, or driver changes.

## Bottom line

Not yet a production alternative — one validated platform and a dependency on NVIDIA's userspace stack. But it demonstrates that demand for reclaimed performance on older accelerators (V100-class hardware is still widely deployed for inference) justifies serious engineering effort, and the same technique could matter more for buyers if validation extends to modern GeForce/Blackwell parts.

## References

- [nvdriver project repository (GitHub)](https://github.com/QuixiAI/nvdriver)
- [Developpez: Un développeur procède à une ingénierie inverse du pilote Nvidia… (Dec 2, 2026)](https://hardware.developpez.com/actu/389714/Un-developpeur-procede-a-une-ingenierie-inverse-du-pilote-Nvidia-et-publie-un-pilote-open-source-pour-le-noyau-Linux-liberant-davantage-de-performances-en-supprimant-les-limitations-logicielles-artificielles/)

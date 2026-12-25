---
title: Arm macOS with the Windfall AMD Metal driver
diataxis: Explanation
domain: ai-infrastructure
topic: hardware-acceleration
source: HackerNews
source_url: https://www.jeffgeerling.com/blog/2026/thelio-astra-hackintosh-with-amd-gpu/
date: '2026-12-25'
keywords:
- knowledge-base
- hardware-acceleration
- ai-infrastructure
- explanations
---
# Arm macOS with the Windfall AMD Metal driver

The article describes an experimental Arm64 macOS stack running on a System76 Thelio Astra with an Ampere Altra Max CPU. It uses the `macos-on-ampere` XNU port plus custom Metal drivers. This is **not supported by Apple**; the article also notes that SIP must be disabled and that some Apple services and hardware-accelerated UI paths remain unreliable.

## Windfall driver architecture

Windfall is a native Arm Metal driver for AMD GPUs. It works with either Pectin or Project Malum and adds support for Polaris-class cards in theory, with RDNA2 and RDNA3 support demonstrated in the article.

![Diagram 1 — explanation-arm-hackintosh-windfall-amd-metal](explanation-arm-hackintosh-windfall-amd-metal-excalidraw-1.svg)

## Concrete hardware findings

- The XNU port has a hard-coded 64-core limit; the author patched around it and observed **126 cores**.
- The 126-core CPU result was about **1.5 TFLOPS FP64** with the author's HPL benchmark, compared with about **1.6 TFLOPS** for all 128 cores in Linux on the same class of hardware.
- The Astra's PCIe Gen4 x16 slots provide about **252 Gbps**. The article contrasts this with Thunderbolt 5 PCIe tunneling at about **64 Gbps** and a Raspberry Pi 5's single PCIe Gen3 x1 lane at **8 GT/s**.
- The author ran `llama-bench`, including Qwen4 35B A3B, and found that PCIe bandwidth and whether the whole model fits in GPU VRAM matter as much as raw GPU compute.
- Driver fixes increased one Geekbench Metal score by an order of magnitude, illustrating how sensitive the experimental stack is to individual driver bugs.

## Practical limits

Safari Metal acceleration, window ghosting, slow application launches, and partial UI acceleration were still problems. Linux is generally the easier and more efficient choice for these machines; the macOS stack is most interesting for hardware-isolated macOS CI, app building, and GPU experimentation rather than as a drop-in replacement for Apple Silicon.

## References

- [Jeff Geerling: An Arm Hackintosh with a Metal driver for AMD RDNA3 GPUs](https://www.jeffgeerling.com/blog/2026/thelio-astra-hackintosh-with-amd-gpu/)
- [Windfall AMD Metal driver](https://github.com/geerlingguy/windfall)
- [Pectin](https://github.com/Cosmo/pectin)
- [Project Malum](https://github.com/Cam396/ProjectMalum)
- [macOS on Ampere](https://github.com/geerlingguy/macos-on-ampere)

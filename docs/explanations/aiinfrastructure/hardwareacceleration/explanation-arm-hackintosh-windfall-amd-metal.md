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

```excalidraw
{
  "type": "drawing",
  "version": 2,
  "source": "https://github.com/excalidraw/excalidraw",
  "elements": [
    {"id": "xnu", "type": "rectangle", "x": 50, "y": 90, "width": 250, "height": 90, "strokeColor": "#1e1e1e", "backgroundColor": "#c4e0f2", "fillStyle": "solid", "strokeWidth": 2, "text": {"content": "Arm64 XNU / macOS\nPectin or Project Malum", "fontSize": 14, "fontFamily": 1}},
    {"id": "windfall", "type": "rectangle", "x": 410, "y": 90, "width": 250, "height": 90, "strokeColor": "#1e1e1e", "backgroundColor": "#f9e0a3", "fillStyle": "solid", "strokeWidth": 2, "text": {"content": "Windfall\nnative Arm Metal driver", "fontSize": 14, "fontFamily": 1}},
    {"id": "gpu", "type": "rectangle", "x": 770, "y": 90, "width": 250, "height": 90, "strokeColor": "#1e1e1e", "backgroundColor": "#cdeac0", "fillStyle": "solid", "strokeWidth": 2, "text": {"content": "AMD GPU\nPolaris / RDNA2 / RDNA3", "fontSize": 14, "fontFamily": 1}},
    {"id": "a1", "type": "arrow", "x": 300, "y": 135, "width": 110, "height": 0, "strokeColor": "#1e1e1e", "backgroundColor": "transparent", "fillStyle": "solid", "strokeWidth": 2, "points": [[0, 0], [110, 0]]},
    {"id": "a2", "type": "arrow", "x": 660, "y": 135, "width": 110, "height": 0, "strokeColor": "#1e1e1e", "backgroundColor": "transparent", "fillStyle": "solid", "strokeWidth": 2, "points": [[0, 0], [110, 0]]}
  ]
}
```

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

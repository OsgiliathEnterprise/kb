---
title: Build and reproduce WholeChip Metal 4.1 FP8 training on Apple M6
diataxis: How-to Guide
domain: ai-infrastructure
topic: hardware-acceleration
source: HackerNews
source_url: https://github.com/RavenscarAI/WholeChip
date: '2026-12-26'
keywords:
- knowledge-base
- hardware-acceleration
- ai-infrastructure
- how-to
---
# Build and reproduce WholeChip Metal 4.1 FP8 training on Apple M6

WholeChip v0.2.0 is an experimental Swift/Metal toolkit for FP8 (`E4M3`) NAX training, Apple Neural Engine probes, and pipelined ANE-teacher/GPU-student distillation. The repository includes build commands and raw benchmark logs, but its results are hardware-specific and were not independently reproduced for this note.

![ANE teacher and FP8 GPU student pipeline](wholechip-ane-gpu-pipeline.svg)

## Architecture relevant to reproduction

- Zero-dependency Swift plus a roughly 170-line Objective-C runtime bridge.
- Dynamic loading of private Apple `AppleNeuralEngine` and `Espresso` interfaces, with `IOSurface`/`MTLBuffer` sharing.
- Metal 4.1 FP8 `matmul2d`, direct-device FlashAttention-2, fused QKV/weight paths, and BF16 gradients and AdamW moments.
- Training modes include `gpu`, `ane`, `hybrid`, `qlora`, and `distill`.
- The optional 30B chat runner is Python/MLX, not pure Swift, and uses `trust_remote_code=True` for a third-party decoder.

## Build and run the probes

```bash
git clone https://github.com/RavenscarAI/WholeChip.git
cd WholeChip
swift build -c release --disable-sandbox
swift test --disable-sandbox

.build/release/ne-probe --skip-compile-loop --output-dir /tmp/wc-probe
.build/release/ne-probe --whole-chip --trials 3 --output-dir /tmp/wc-probe
```

The repository reports 32/32 tests passing on its test system. Private Apple APIs can change between macOS releases and are not suitable for Mac App Store distribution.

## Reproduce the tiny training and MLX baseline

```bash
.build/release/ne-train --preset stories110m --mode gpu --fp8 \
  --data /path/to/tinystories_data00.bin --format uint16 \
  --steps 400 --gpu-batch 8 --gpu-micro 4 --lr 3e-4 --cosine \
  --val-every 50 --val-seqs 64

python3 scripts/bench_mlx_stories110m.py \
  --data /path/to/tinystories_data00.bin \
  --batch 8 --micro 1 --steps 40 --trials 3
```

Use identical data and batch settings when comparing FP8 with the MLX BF16 baseline. The repository's warm Stories110M results report **2.09×–2.40×** compiled-MLX throughput depending on batch/microbatch configuration.

## Reproduction details verified against the repository

- Warm three-trial medians are **26,549 tok/s vs 12,725 tok/s** at `b=8, m=1` (**2.09×**) and **32,876 tok/s vs 13,837 tok/s** at `b=8, m=4` (**2.38×**). The `b=8, m=8` comparison is **34,251 vs 14,263 tok/s** (**2.40×**), but MLX trials 1–2 hit memory pressure on the 16 GB machine; that ratio is against trial 3, not a stable three-trial median comparison.
- The FP8/FP16 training comparison also includes attention/QKV fusion and different gradient/moment implementations. Use the identical-kernel 4096³ control for a cleaner precision-only comparison.

## Reported evidence and caveats

- A same-kernel 4096³ control measured **32.75 TFLOPS** in FP8 versus **15.92 TFLOPS** in FP16.
- In the 400-step Stories110M run, FP8 reached held-out validation loss **3.2388** in **108.2 s**, versus FP16 **3.2105** in **180.0 s**; the loss difference was **+0.028 nats**.
- Distillation improved held-out loss from **4.0686** to **4.0429**, but end-to-end throughput fell from **73,766 tok/s** for the student alone to **55,718 tok/s** with the teacher. The repository also reports that warm GPU-only FP8 outperformed the hybrid mode.

Do not treat throughput alone as proof of better training: compare held-out loss, data, batch configuration, and total wall-clock cost.

## Limits before adoption

All reported hardware results come from one stock **16 GB Apple M6 Mac mini** running **macOS 27.2.1**. The trainer does not yet implement gradient clipping, multi-node distributed training, or general Hugging Face pretrained-weight loading. Some serving paths use synthetic weights or simulated acceptance rates and do not perform real generation. Review the AGPL-3.0/commercial licensing and the Python runner's remote-code requirement before use.

## References

- [RSS article and primary repository: WholeChip](https://github.com/RavenscarAI/WholeChip)
- [WholeChip technical report DOI](https://doi.org/10.5281/zenodo.25623941)
- [Repository benchmark results](https://github.com/RavenscarAI/WholeChip/blob/main/docs/results/v0.2.0-benchmarks-apple-m6-26b131.md)

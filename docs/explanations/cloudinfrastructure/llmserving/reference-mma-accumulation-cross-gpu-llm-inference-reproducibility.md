---
title: Not All Dot Products Are Equal — MMA Accumulation Microarchitecture and Cross-GPU
  LLM Inference Reproducibility
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Not All Dot Products Are Equal: The Hidden MMA Arithmetic Design Space
  Drives Cross-Architecture LLM Inference Gaps (arXiv:2612.26952)'
source_url: https://arxiv.org/abs/2612.26952
date: 2026-12-17
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Not All Dot Products Are Equal — The MMA Accumulation Design Space

## Overview

The same LLM, quantized to the same Microscaling (MX) format, produces **different scores on NVIDIA Hopper vs. Blackwell GPUs**. This paper isolates the cause: the matrix multiply-accumulate (MMA) **accumulation microarchitecture** — a detail the Open Compute Project (OCP) MX specification deliberately leaves *implementation-defined*. Using a bit-accurate emulation framework, the authors show this single hardware choice is the sole source of deterministic inference-score discrepancies between architectures, and they quantify what a standardized accumulation semantics could save in silicon area and energy.

## Why It Matters

- Low-precision (FP8, MXFP4, NVFP4) inference results are **not reproducible across GPU platforms** unless the MMA accumulation semantics are also specified. Benchmark numbers, eval scores, and regression tests that mix GPU generations are silently incomparable.
- The gap is *deterministic*, not noise: it is baked into how partial products are aligned, rounded, and summed inside the tensor core.

## Key Technical Results

| Finding | Detail |
|---------|--------|
| Root cause | MMA accumulation microarchitecture alone explains Hopper↔Blackwell score gaps on identically MX-quantized models |
| Emulation fidelity | Emulated MMA configs on different physical GPUs reproduce **bit-exact log-probabilities** matching native execution across all evaluated LLM benchmarks |
| Tooling | Bit-accurate MMA emulation framework, runs accumulation semantics of commercial MMA units on CUDA cores, integrated into **vLLM** for end-to-end (LLM + VLM) evaluation |
| Design space sweep | Across FP8 / MXFP4 / NVFP4, the model's *iso-accuracy threshold* lies well **below** commercially deployed precision levels |
| Hardware synthesis | Pareto-optimal configs in the iso-accuracy region: **18.6–20.4% lower area, 16.3–16.7% lower energy** vs. commercially deployed configs |
| Open source | Framework + evaluation infra released: https://github.com/IDSLab-SKKU/NADPE |

## Method Sketch

The authors use **cross-architecture emulation**: reimplement a target GPU's internal accumulation arithmetic on another GPU's CUDA cores, then compare log-probabilities. When emulation of GPU A's semantics on GPU B reproduces A's native outputs bit-exactly, the accumulation semantics are proven to be the (only) differentiator. Sweeping the space of rounding/alignment/accumulation-precision parameters maps the design space and locates iso-accuracy regions; RTL synthesis converts those regions into area/energy targets.

## Operational Guidance for LLM Serving

1. **Pin the GPU architecture in eval contracts** — model card + quantization format is no longer sufficient for reproducibility; record the MMA accumulation semantics (i.e., the concrete GPU generation).
2. **Cross-generation A/B tests of quantized models are confounded** by tensor-core internals; use an emulation harness (like NADPE) to separate algorithmic changes from hardware drift.
3. **Spec-gap awareness**: OCP MX standardizes storage/scaling, *not* accumulation — until it does, "same format, same model" ≠ "same inference".
4. The iso-accuracy result suggests current deployed low-precision configs over-provision accuracy relative to what models need — relevant to serving-cost optimization.

## References

- Paper: https://arxiv.org/abs/2612.26952 (cs.LG / hardware)
- Code: https://github.com/IDSLab-SKKU/NADPE
- Related: [[explanation-reference-bench-the-weights-agent-weight-space-debugging]], [[explanation-mismeasure-of-toxicity-score-reproducibility]]

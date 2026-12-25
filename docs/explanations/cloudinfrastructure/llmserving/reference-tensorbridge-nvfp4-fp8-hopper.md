---
title: 'TensorBridge: Bridging Microscaled FP4 Weights to FP8 Tensor Cores for LLM
  Serving'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: TensorBridge: Bridging Microscaled FP4 Weights to FP8 Tensor Cores
  for LLM Serving (arXiv:2612.39491)'
source_url: https://arxiv.org/abs/2612.39491
date: 2026-12-23
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# TensorBridge — Software-Defined NVFP4 Execution on Hopper

## Overview
TensorBridge lets NVFP4 checkpoints run on NVIDIA Hopper GPUs without materializing expanded weights. Hopper lacks native NVFP4 Tensor Core support, so the system constructs FP8-compatible Warp Group MMA operands in registers and uses FP8 Tensor Cores for the main matrix path.

## Problem Statement
Running W4A8 inference on Hopper can require offline conversion or expanded weights, increasing memory traffic and changing the checkpoint representation. Native FP8 support offers a possible execution path, but the operands must preserve NVFP4 payloads and group scales.

## Key Contribution
- Register-level construction of FP8-compatible operands from NVFP4 weights and scales.
- A software-defined execution path that avoids expanding NVFP4 checkpoints.
- An open-source implementation and accuracy/performance comparison against BF16, W4A8 and NVFP4A16 baselines.

## Technical Approach
Each NVFP4 value uses an E2M1 payload, with E4M3 scales shared across groups of 16 values. Because Hopper CUDA cores do not provide FP8 multipliers, TensorBridge approximates the payload-scale operation with floating-point multiply-add and uses shifts/adds where appropriate. The resulting FP8 operands are consumed by Hopper WGMMA Tensor Cores.

## Results
- Average zero-shot accuracy: **71.98%**.
- Accuracy is **0.28 point below BF16** and **0.59 point above W4A8** in the reported comparison.
- Geometric-mean speedup: **1.15×** over vLLM CUTLASS W4A8 and **2.62×** over NVFP4A16 Marlin.
- The published version is associated with DOI **10.1145/3828523.3857032** (SIGOPS ATC 2026).

## Relevance to Our Domain
TensorBridge is useful for Hopper deployments that want compact checkpoints without a separate expanded-weight kernel. Its register-level construction and accuracy results are architecture-specific; native NVFP4 support on newer hardware changes the trade-off.

## References
- Paper: https://arxiv.org/abs/2612.39491
- Implementation: https://github.com/CLab-HKUST-GZ/atc26-tensorbridge
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.39491
- Published DOI: https://doi.org/10.1145/3828523.3857032

## Grounding note
Checked on 2026-12-25 against the arXiv API, abstract and Crossref. The implementation link and baseline names were corrected; the DOI is the paper's published-version DOI, not a separate Hopper-kernel reference.

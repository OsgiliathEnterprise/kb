---
title: NexTron — RAM-Centric Training Engine for Frontier Models (Spec Sheet)
diataxis: Explanation
domain: ai-machine-learning
topic: ml-ops
source: arXiv
source_url: https://arxiv.org/abs/2612.20313
date: '2026-12-15'
keywords:
- knowledge-base
- ml-ops
- ai-machine-learning
- explanations
---
# NexTron — RAM-Centric Training Engine for Frontier Models (Spec Sheet)

## Overview
NexTron (Physion Labs) is a GPU-agnostic LLM training engine whose core architectural bet is that **model scale should not be bounded by GPU HBM capacity**. Persistent model states (parameters, optimizer state) live in host RAM; GPU HBM holds only the working set of the current computation, with the runtime overlapping data movement and state updates under GPU execution. The claimed consequence: larger batches, less activation recomputation, longer contexts, and far higher utilization from the same GPUs.

## Problem Statement
Mainstream engines (Megatron Core/Bridge, DeepSpeed ZeRO-3) tie achievable model scale and efficiency to GPU memory capacity, forcing aggressive recomputation and limiting batch size and context length. The paper argues the software, not just the hardware, encodes this constraint.

## Architecture Summary
| Aspect | Detail |
|---|---|
| State placement | Persistent states in host RAM; GPU HBM = working set only |
| Overlap | Data movement + state updates overlapped with GPU compute |
| Model coverage | 14 open dense + MoE models, 4B → 2.8T parameters |
| Hardware | 8–224 NVIDIA H100; also 8× AMD Instinct MI325X (same engine) |
| RL mode | GRPO training with vLLM rollouts, up to 96 GPUs, 8 models |

## Key Numbers (as reported by the authors)
- **BF16 MFU**: up to 54.9% on H100; 45.6% on 8× MI325X.
- **MoE pre-training scaling**: 97.5% of linear throughput at 224 GPUs.
- **Long-context flagship**: full-parameter training of 2.8T-param Kimi-K3.1-Pro at million-token context.
- **Throughput vs baselines**: 1.13–6.6× per-GPU vs NVIDIA's fastest published Megatron Bridge runs (incl. one FP8); 3.35–21.4× vs Megatron Core and DeepSpeed ZeRO-3.
- **AMD vs NVIDIA**: up to 4.44× vs ROCm+Megatron; 1.22–1.67× its own H200 throughput on same-model MI325X runs.
- **RL**: 1.3–3.3× GRPO iteration throughput vs veRL and Miles on Qwen3.8-27B (16 GPUs).

## Caveats for Consumers of These Numbers
- Comparisons are against *published* Megatron/DeepSpeed configurations, not necessarily best-tuned internal baselines.
- Vendor-reported single-engine evaluation; independent replication not yet visible.
- "GPU-agnostic" demonstrated on two vendors (NVIDIA, AMD), which is still a narrow claim of generality.

## Relevance to Our Domain
A useful reference point for infra capacity planning: RAM-offload training engines shift the bottleneck from HBM to host memory bandwidth and PCIe/NVLink-C2C transfer, changing how training clusters should be provisioned (RAM bandwidth per GPU becomes a first-class spec). Cross-link: B300 multi-node fine-tuning field report, performance-foundations parallel/distributed reasoning reference.

## References
- Paper: https://arxiv.org/abs/2612.20313 (arXiv:2612.20313, cs.CL/cs.DC, submitted 2026-12-12)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.20313

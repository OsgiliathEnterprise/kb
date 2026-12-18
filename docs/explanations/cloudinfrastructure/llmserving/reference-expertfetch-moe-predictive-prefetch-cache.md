---
title: 'ExpertFetch: An Autonomous Engine for Predictive Prefetching and Deterministic
  Caching in LLMs'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: ExpertFetch: An Autonomous Engine for Predictive Prefetching and Deterministic
  Caching in LLMs (arXiv:2612.27039)'
source_url: https://arxiv.org/abs/2612.27039
date: 2026-12-18
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# ExpertFetch: An Autonomous Engine for Predictive Prefetching and Deterministic Caching in LLMs

## Overview

ExpertFetch is a hardware caching unit placed **alongside the GPU L2** that handles Mixture-of-Experts weight movement. It bundles three functions into one autonomous engine: predicting which experts the router will select next, prefetching those weights into on-chip cache ahead of demand, and deterministically managing residency/reclamation. The premise: MoE expert footprints are small and routing is partially predictable, but existing software prefetchers only address CPU↔GPU transfers — the on-chip opportunity sits largely unexploited.

## Architecture Components

| Component | Function |
|-----------|----------|
| **Compact neural expert predictor** | Anticipates future expert selections from routing context; adapts online via **near-memory computation** (no host round-trip for weight updates) |
| **Prefetch controller** | Rate/interference management — bounds prefetch traffic so it does not starve memory accesses issued by executing inference kernels |
| **Kernel metadata residency protocol** | Expert weights stay pinned until the kernels consuming them retire; cache space is reclaimed deterministically on kernel completion (no eviction guesswork for in-flight experts) |

## Measured Results (trace-driven simulation, real BurstGPT workloads)

| Latency metric | Reduction |
|----------------|-----------|
| Mean TTFT (time-to-first-token) | **−29.4%** |
| Mean TPOT (time-per-output-token) | **−40.2%** |
| End-to-end latency | **−37.5%** |

## Design Notes & Comparisons

- **Deterministic vs probabilistic caching**: kernel-metadata-driven reclamation removes the classic race where an expert is evicted while a kernel is still reading it — the correctness anchor that lets the cache run aggressively.
- **Predictor placement**: keeping the predictor compact and near-memory means prediction cost stays off the critical path and adaptation tracks workload drift (online learning against routing history).
- Positions itself against software offloading stacks (vLLM-style host prefetch, MoE-CORE-style residency schedulers) by moving the whole policy into a dedicated on-chip unit rather than driver/runtime software — different point in the hardware/software design space, complementary to system-level schedulers.

## Caveats

Results are from trace-driven simulation, not silicon or modified-GPU emulation; production numbers (area, power, predictor overhead on real L2 budgets) remain open questions. Evaluate as an architecture study, not a deployable artifact.

## Relevance to Our Domain

Completes the MoE-serving picture in our llm-serving corpus: system-level residency coordination (MoE-CORE), policy studies (cache eviction), analytical models (roofline, TPOT prediction) — and now the hardware unit on the horizon. Useful reference when reasoning about where MoE latency budgets will come from over the next hardware generation.

## Cross-Checks (verified 2026-12-18)
- **Metadata verified against arXiv**: v1 submitted 2026-12-16, cs.AR (+cs.LG, cs.PF), 7 pages / 11 figures, **submitted to DAC 2027** — consistent with the "architecture study, not deployable artifact" framing. Authors: Abhishek Tyagi, Bharadwaj Veeravalli, Xuanyao Fong. All latency deltas (−29.4% TTFT / −40.2% TPOT / −37.5% E2E) match the abstract exactly.
- **Workload provenance**: BurstGPT is a real public trace suite (HPMLL, arXiv:2401.17644) of ChatGPT/GPT-4 API requests — so the trace-driven evaluation is reproducible against public data, a point in the paper's favor despite being simulation-only.

## References

- Paper: https://arxiv.org/abs/2612.27039
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.27039
- BurstGPT workload: https://arxiv.org/abs/2401.17644 · https://github.com/HPMLL/BurstGPT

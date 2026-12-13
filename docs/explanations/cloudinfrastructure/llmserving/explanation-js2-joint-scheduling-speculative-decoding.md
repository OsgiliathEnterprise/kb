---
title: 'JS$^2$: Joint Scheduling and Speculative Decoding for Efficient Agentic LLM
  Inference'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: JS$^2$: Joint Scheduling and Speculative Decoding for Efficient Agentic
  LLM (arXiv:2611.38629)'
source_url: https://arxiv.org/abs/2611.38629
date: 2026-12-02
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# JS$^2$: Joint Scheduling and Speculative Decoding for Efficient Agentic LLM Inference

## Overview
JS² (Zijian Wen et al., submitted 2026-11-28) is a bottleneck-aware LLM serving system that **jointly optimizes speculative decoding (SD) and agent-level scheduling** for agentic workloads — the kind where an agent runs interdependent LLM calls interleaved with tool executions. Implemented on vLLM and SGLang, it achieves up to **2.10× speedup in average Job Completion Time (JCT)** over the best baselines while keeping tail latency and throughput comparable.

## Problem Statement
Agentic serving differs from chat serving in ways that break single-knob optimizations:
- The objective is **end-to-end JCT** of a job made of many LLM calls, not per-request TTFT/TPOT.
- Measurements show the dominant bottleneck **shifts with load**: decoding latency at low concurrency, **queueing delay at high concurrency**.
- Speculative decoding accelerates decoding but can *degrade* performance under heavy load; existing Adaptive SD (ASD) approaches are reactive, pay overhead when speculation is disabled, and give the upper layer no control.
- Dynamic arrivals plus intermittent tool executions cause **batch-size fluctuations** that neither scheduling-only nor SD-only approaches handle.

## Key Insight
**Prioritizing tasks with fewer remaining LLM requests reduces queueing delays and shortens high-batch periods — which in turn creates more opportunities where speculation is actually beneficial.** Scheduling and SD are coupled: the scheduler shapes the load regime that determines whether SD helps or hurts.

## Technical Approach
- **Externally controllable, iteration-level SD switching**: separate CUDA Graphs for the native-SD and non-SD paths let the system flip between them per iteration with minimal disabled-SD overhead, while remaining compatible with existing ASD logic.
- **Remaining-step estimation** from three signals: explicit plans (when the agent provides one), prompt-derived execution state, and hierarchical matching against historical trajectories.
- **Load-adaptive SD selection**: offline profiling plus near-future load estimation decide when speculation should be on.
- The two mechanisms are coordinated: remaining-step-aware scheduling feeds the load model that drives SD selection.

## Results
Evaluated across 3 LLMs, 4 workloads, 3 workflows, 2 GPU platforms, and 2 real-world serving traces:
- Up to **2.10× average JCT speedup** vs. best baselines
- Comparable tail latency and throughput (no SLO regression)
- Code: https://github.com/Wenz0101/JS2

## Relevance to Our Domain
This is one of the first systems papers to treat *agent-level scheduling* and *speculative decoding* as one joint optimization problem rather than two independent serving knobs. It extends the existing notes on adaptive speculative decoding (e.g., asymmetric draft models, edge-cloud SD) with the agentic-workload dimension: JCT as objective, tool-execution gaps as load structure, and CUDA-Graph-based iteration-level switching as the low-overhead mechanism to make "turning speculation off" cheap. The remaining-step estimation tricks (plans + prompt state + trajectory matching) are directly reusable for any agent-serving stack.

## References
- Paper: https://arxiv.org/abs/2611.38629
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.38629
- Code: https://github.com/Wenz0101/JS2

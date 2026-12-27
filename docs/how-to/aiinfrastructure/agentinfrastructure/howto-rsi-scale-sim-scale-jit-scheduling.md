---
title: 'RSI-Scale: Evolving Agentic Data Synthesis Systems at Scale in Minutes'
diataxis: How-to Guide
domain: ai-infrastructure
topic: agent-infrastructure
source: arXiv
source_url: https://arxiv.org/abs/2612.40527
date: 2026-12-24
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- how-to
---
# RSI-Scale — Fast Evolution of Agentic Cluster Scheduling Policies

## Overview
RSI-Scale is a serving-orchestration method for agentic data-synthesis clusters. It combines executable just-in-time scheduling policies with Sim-Scale, a CPU simulator used to test candidate policies away from the live serving path.

## Problem Statement
Agentic data synthesis creates shifting cluster workloads that static schedulers handle poorly. Evaluating candidate scheduling policies on GPUs is expensive, while existing simulators can be too slow for iterative recursive self-improvement.

## Key Contribution
- A programmable policy runtime updates admission, routing, and prefill/decode role decisions online without interrupting running jobs.
- Sim-Scale provides fast, agent-calibrated CPU simulation for off-path policy search.
- The two paths separate live execution from policy evolution, allowing candidate policies to be tested before an atomic live switch.

## Technical Approach
A JIT policy is executable code that observes cluster state and jointly controls admission, replica routing, and prefill/decode placement. Sim-Scale replays workload traces and returns queueing, cache, and migration diagnostics. Live updates preserve in-flight calls and session placement while switching policies incrementally.

## Procedure
1. Expose the cluster state needed by admission, routing, and prefill/decode policy functions.
2. Replay recorded workloads in Sim-Scale and generate a candidate scheduling policy with diagnostics.
3. Validate the candidate off the GPU serving path and compare its predicted throughput and resource behavior.
4. Apply the selected policy as an incremental live update with atomic switches while active sessions and calls continue.
5. Monitor reaction time, policy-update latency, throughput, and request errors during bursts or engine degradation.

## Results
- Sim-Scale predicted live throughput within 1.3% mean error and ran 45–200× faster than Frontier at zero GPU cost in the reported comparison.
- RSI-Scale evolved policies in 1.5–2.2 minutes per iteration, increased throughput monotonically on every evaluated workload, and reached 1.11–4.64× the strongest baseline under heavy load.
- On clusters serving over 400K multi-turn agents, the system reacted to traffic bursts and engine brownouts within 4–5 seconds and applied incremental updates in 12–40 seconds with millisecond atomic switches and zero request errors.
- Live updates improved sustained throughput by up to 1.91× over ThunderAgent under tight KV memory, and by up to 29.8% over llm-d without KV pressure.

## Relevance to Our Domain
This note fits Agent Infrastructure because it makes cluster scheduling itself evolvable while preserving live service. It is also relevant to LLM serving and recursive self-improvement; simulator fidelity and live shadow validation remain important deployment controls.

## References
- Paper: https://arxiv.org/abs/2612.40527
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.40527?fields=title,citationCount,year
- Related work, ShadowSched: https://arxiv.org/abs/2612.14428

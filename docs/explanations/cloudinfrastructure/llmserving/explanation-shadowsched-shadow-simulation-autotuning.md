---
title: 'ShadowSched: Optimizing LLM Scheduling Continually with In-Production Shadow
  Simulation'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: ShadowSched: Optimizing LLM Scheduling Continually with In-Production
  Shadow (arXiv:2612.14428)'
source_url: https://arxiv.org/abs/2612.14428
date: 2026-12-10
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# ShadowSched: Optimizing LLM Scheduling Continually with In-Production Shadow Simulation

## Overview
First large-scale characterization of **deployed intra-cluster LLM request scheduling policies** at Alibaba Bailian, a top-tier model-as-a-service provider, plus the system built to fix what the characterization found missing: the ability to customize and validate each cluster's scheduling policy continually, at production scale. Today manual policy development is slow and small testbeds can't reproduce online behavior, so policy updates lag production.

## Problem Statement
Two obstacles block continual scheduling-policy improvement at scale:
1. **Simulation-only validation is untrustworthy** — simulator/production deviations can produce policies that actively hurt online serving.
2. **Rapid simulator iteration** is required because models, hardware, and inference engines change constantly, and offline policy search needs fast simulation with cluster-wide fidelity.

## Key Contribution
ShadowSched continually autotunes per-cluster policies on full-scale, **CPU-only simulated clusters**, using two mechanisms:
- **In-production shadow simulation**: production gateway requests are replicated to simulated clusters, so candidate policies are validated against real traffic — checking simulator fidelity and comparing candidates side by side. Practical because LLM serving is GPU-heavy; off-path CPU simulation is cheap.
- **Two-phase search**: policies/hyperparameters are searched **offline on recorded traces** (no gateway overhead), and only the top-K candidates are shadow-simulated online.
- A **modular, fast simulator** that models cluster-wide control flow and localizes errors per module — so **coding agents can recalibrate the simulator itself**, keeping simulator and policy iteration each within a day (example cycle: 52 CPU-minutes offline search + 6 hours online shadowing).

## Results
- Deployed at Bailian for one month across multiple **thousand-GPU clusters** serving models up to **2.4T parameters**.
- Shadow simulation matches online **mean latency within 8%** over multi-day runs.
- Autotuned policies beat human-tuned ones: e.g. **13% lower mean latency and 27% lower P90 latency**; rolled out to similar clusters.

## Why This Matters
For anyone operating GPU fleets: this establishes shadow simulation as the missing CI layer for scheduler changes — validate on replicated production traffic before rollout, and treat simulator fidelity itself as a continuously tested property. The "coding agents recalibrate the modular simulator" pattern is also a concrete, low-risk way to use LLM agents in the infra-ops loop (the agent edits simulator modules where errors are localized and checkable, not production).

## See Also
- [[how-to-carta-agent-serving-memory-coordination]] — another serving-layer control loop (admission/eviction coordination)

## References
- Paper: https://arxiv.org/abs/2612.14428 (cs.DC, cs.AI)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.14428

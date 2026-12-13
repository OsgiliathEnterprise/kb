---
title: 'AdaptShift: Reducing GPU Energy in LLM Serving under Changing Loads and Variable
  Clock Transition Delays'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: gpu-compute
source: 'arXiv: AdaptShift: Reducing GPU Energy in LLM Serving under Changing Loads
  and Variable (arXiv:2611.41045)'
source_url: https://arxiv.org/abs/2611.41045
date: 2026-12-01
keywords:
- knowledge-base
- gpu-compute
- cloud-infrastructure
- how-to
---
# AdaptShift: Reducing GPU Energy in LLM Serving under Changing Loads and Variable Clock Transition Delays

## Overview
AdaptShift is an iteration-level GPU frequency controller for LLM serving. It picks the most energy-efficient operating point for each serving iteration under latency SLOs while explicitly modeling the time a clock change takes to take effect — the variable downshift delay that breaks naive DVFS on short workloads. Implemented in SGLang and evaluated on three GPU types with two production traces, it saves up to 40.2% GPU energy versus NVIDIA's default frequency management and beats prior controllers (throttLL'eM, GreenLLM) on both efficiency and SLO violations.

## Problem Statement
The most energy-efficient GPU frequency varies with serving load — but a frequency change does not apply instantly; the clock transition itself takes time, and that delay can be longer than the workload phase it was meant to serve. A controller that ignores transition latency either misses its savings (the downshift lands after the quiet phase is over) or risks SLO violations (the upshift arrives too late).

## Key Contribution
Three components working together:
1. **Iteration Latency Predictor** — composes reusable kernel performance models to predict an iteration's latency at candidate frequencies, without re-profiling per workload.
2. **Dual-Objective Frequency Selector** — uses the latency predictions plus a GPU power model to choose the *lowest-energy* frequency that still meets the iteration's latency budget (energy and SLO optimized jointly).
3. **Adjustment Decision Maker** — combines the expected duration of the upcoming workload with a measured distribution of downshift effective times, and estimates whether a proposed downshift will actually take effect early enough to save energy. Transitions predicted to be too late are skipped, avoiding wasted (and sometimes harmful) clock churn.

## Technical Approach
To reproduce this workflow:

1. **Build reusable kernel performance models** across the GPU's frequency range, then compose them per iteration to predict latency at each candidate frequency.
2. **Select a dual-objective operating point per iteration**: given the predicted latencies and a power model for the GPU, choose the lowest-energy frequency whose predicted latency fits the iteration's SLO budget.
3. **Gate every downshift on transition timing**: maintain a measured distribution of effective downshift times; before committing to a lower clock, estimate whether it will take effect within the expected remaining duration of the current workload phase — skip the transition if not.
4. **Integrate at the serving engine level** (the reference implementation hooks SGLang) so frequency decisions are made per iteration with visibility into both dense and MoE model workloads, colocated serving, and prefill-decode disaggregation.

## Results
Evaluated on 3 GPU types and 2 production traces, covering dense and MoE models under colocated serving and prefill-decode disaggregation:
- Up to **40.2% GPU energy savings** and up to **1.67× output tokens per joule (TPJ)** versus NVIDIA's default frequency management.
- Versus throttLL'eM and GreenLLM: up to **1.41× TPJ** while reducing TTFT and TPOT SLO violation rates by up to **2.67×** and **22.5×** respectively — i.e., more efficient *and* more reliable, not a trade-off.

## Relevance to Our Domain
Complements our gpu-compute energy coverage (GPU excursion management, power-wall kernel optimization) with the serving-side control loop: where those notes characterize what happens to power and frequency, AdaptShift specifies how to *drive* frequency at iteration granularity under SLOs. The transition-delay gating is the transferable insight — any DVFS policy for bursty inference workloads must model clock-change latency or it will systematically miss savings on short phases. Practical for FinOps-minded operators running SGLang fleets.

## References
- Paper: https://arxiv.org/abs/2611.41045
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.41045

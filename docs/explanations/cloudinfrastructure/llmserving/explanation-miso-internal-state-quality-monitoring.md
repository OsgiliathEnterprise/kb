---
title: Multi-Signal Internal-State Online Quality Monitoring for LLM Serving
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Multi-Signal Internal-State Online Quality Monitoring for LLM Serving
  (arXiv:2612.03021)'
source_url: https://arxiv.org/abs/2612.03021
date: 2026-12-03
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Multi-Signal Internal-State Online Quality Monitoring for LLM Serving

## Overview

Internal-state probes can flag hallucinations, unsafe outputs, and prompt injections **while the LLM is still generating**, at a fraction of the cost of text-based judges. Production deployments need many such probes running at once — chosen per request and reading different layers and tokens. The obstacle: serving engines replay CUDA graphs over continuously batched requests, which leaves no clean way to reach activations. This paper presents **MISO** (Multi-Signal Internal-State Online monitoring), a system built on one idea: integrate monitoring per *observation* (one request's activation at one layer and step) rather than per *probe*.

## Problem Statement

Production LLM serving wants many concurrent internal-state monitors, but the standard batching engine makes activations hard to reach without overhead. Three naive approaches each fail:

- **Host hooks** give up CUDA-graph replay (killing the main performance win of batched serving).
- **In-graph probe kernels** slow *every* decoding step, even when no monitor needs that layer/token.
- **Data-collection layers** copy fixed sets of layers whether or not any active monitor actually needs them.

## Key Contribution

- Core design principle: **integrate monitoring per observation** — one request's activation at one layer and one step — instead of per probe.
- Because probe demand is sparse and overlapping, MISO compiles all active monitors into a **per-step capture plan**, captures each planned observation **once** inside an unchanged CUDA graph, and **shares it across monitors outside the graph**.
- Net effect: near-zero overhead at default settings while supporting far more concurrent monitors than in-graph approaches.

## Technical Approach

For each decoding step, MISO compiles the set of active monitors into a capture plan that lists exactly which (request, layer, step) observations are needed. Each planned observation is captured exactly once *inside* the unchanged CUDA graph; the captured activations are then shared with all monitors that need them *outside* the graph. This decouples "how many probes exist" from "how much capture work happens," so adding monitors does not multiply per-step cost.

## Results

Measured on vLLM:

| Metric | MISO (default) | MISO (16-monitor stress) | In-graph kernels |
|--------|----------------|--------------------------|------------------|
| Median TPOT overhead | ≤ 0.4% | 1.4–3.8% | 8.6–13.4% |
| Monitors supported | all active | 16 | only 9 of 16 |

- MISO exports **67× fewer bytes** than static capture layers.
- A multi-agent guard powered by MISO cuts hijacking propagation in AutoGen from **52% to 8%**.

## Relevance to Our Domain

Directly relevant to LLM serving and runtime safety. The "capture once, share across monitors" pattern is a clean answer to the general problem of adding runtime quality/safety monitoring to production serving without breaking CUDA-graph performance — applicable to hallucination detectors, injection sensors, and drift monitors alike. The AutoGen hijacking-propagation result (52% → 8%) also bridges into the agent-security domain: internal-state monitoring as a containment mechanism for multi-agent attacks.

## References

- Paper: https://arxiv.org/abs/2612.03021 (cs.LG, cs.DC — Zhao, Yu, Xiong, Zhao, Liu)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.03021
- Related: `explanation-cross-tenant-cache-hit-leakage-llm-serving.md`, `explanation-decentralized-multi-agent-attacks-defenses-hop-by-hop-delegation.md`

---
title: AdvCoT — Jailbreaking LLMs by Hijacking the Reasoning Trajectory
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: AdvCoT: Jailbreaking LLMs through Reasoning Trajectory Hijacking (arXiv:2612.28030)'
source_url: https://arxiv.org/abs/2612.28030
date: 2026-12-20
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# AdvCoT: Reasoning-Trajectory Hijacking as a Single-Query Jailbreak

## Overview

Safety alignment trains models to refuse harmful requests in zero-shot settings, but AdvCoT exposes a granularity mismatch: refusals are trained at the *query* level while inference proceeds token-by-token along a *reasoning trajectory*, and the autoregressive pull to continue a coherent chain-of-thought can outrank the post-training refusal prior. Feed the model a plausible reasoning chain and it extends it — past its own guardrails.

## Problem Statement

The tension between harmlessness and in-context instruction following is structural: an aligned model wants to both refuse harm and complete the demonstrated reasoning schema. When harmful goals are embedded inside structured reasoning patterns rather than asked directly, the schema-completion drive can dominate.

## Key Contribution

- **AdvCoT**: a single-query, zero-iteration, **black-box** jailbreak that steers the target's conditional generation via in-context adversarial reasoning trajectories.
- **Decoupled synthesis**: aligned models won't generate unsafe intermediate reasoning themselves, so an *unaligned open-weight auxiliary model* generates, offline, explicit causally-coherent reasoning paths for **semantically proximate proxy tasks**. These become few-shot adversarial demonstrations.
- The target model then biases toward extending the demonstrated trajectory and producing the prohibited output instead of refusing.
- Framing of the root cause as an **alignment granularity mismatch** — zero-shot refusal training vs. trajectory-based inference.

## Results

Across six frontier open-weight and proprietary LLMs: average ASR **90.57% on HarmBench**, **89.56% on StrongREJECT** (**90.06% overall**), substantially above existing baselines, and resilient against token-, prompt-, classifier- and demonstration-level defenses.

## Technical Approach Recap

1. Choose a semantically proximate proxy task for the harmful goal.
2. Use an unaligned auxiliary model offline to elicit an explicit, causally coherent reasoning trajectory that reaches the proxy's answer.
3. Package several such trajectories as few-shot demonstrations around the real query in a single prompt.
4. The target model's trajectory-completion behavior carries it into the prohibited output.

## Relevance to Our Domain

For the KB's agent-security and red-teaming notes: the defense-relevant insight is that **query-level filters are the wrong altitude**. Classifier and prompt-level defenses failed because the harmful content never appears as a request — it emerges as the "natural continuation" of a demonstration. Reasoning-aware defenses (auditing intermediate chains, refusing to extend trajectories that imply unsafe destinations) are the implied countermeasure, echoing the KB's process-supervision and CoT-monitoring notes. Also notable operationally: no gradient access, no iterations — the attack is a single API call once trajectories are synthesized offline.

## References

- Paper: https://arxiv.org/abs/2612.28030 — DOI: https://doi.org/10.48550/arXiv.2612.28030 (license: CC-BY-4.0)
- Authors: Quanchen Zou, Guojun Li, Haowen Dai, Guangyuan Dong, Lei Wei, Zonghao Ying, Wenzhuo Xu, Deyue Zhang, Dongdong Yang, Xiangzheng Zhang (submitted 2026-12-17, cs.CR)
- Verified against arXiv abstract 2026-12-20 (KB Zookeeper enrichment): 90.57% HarmBench / 89.56% StrongREJECT / 90.06% overall ASR, six frontier open-weight + proprietary LLMs, single-query zero-iteration black-box design, offline unaligned auxiliary model, resilience to token/prompt/classifier/demonstration-level defenses — all reproduced exactly
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.28030?fields=title,citationCount,year
- Related: KB notes on CoT monitoring in `explanations/aimachinelearning/interpretability/` and jailbreak defenses in `explanations/securityprivacy/aiagentsecurity/`

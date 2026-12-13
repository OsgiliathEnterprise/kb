---
title: 'The Price of Hiding the Route: Lower Bounds and Mechanisms for Routing Privacy
  in Mixture-of-Experts Inference'
diataxis: Explanation
domain: security-privacy
topic: llm-privacy
source: 'arXiv: The Price of Hiding the Route: Lower Bounds and Mechanisms for Routing
  Privacy (arXiv:2612.10721)'
source_url: https://arxiv.org/abs/2612.10721
date: 2026-12-07
keywords:
- knowledge-base
- llm-privacy
- security-privacy
- explanations
---
# The Price of Hiding the Route: Routing Privacy in MoE Inference

*Zhongjiang Yao, Shuangshuang Liang, Chun Yang. arXiv:2612.10721 (cs.CR), submitted 2026-12-07.*

## Overview
MoE inference leaks information through *which experts a token activates*. This paper quantifies the leakage, proves lower bounds showing that cheap obfuscation cannot stop it, and concludes that only full expert coverage — running every expert for every token — reduces attackers to chance, at substantial compute cost.

## Problem Statement
Because MoE routing is content-dependent, an observer of execution patterns (batch interference, cache and timing side channels, network timing) can infer properties of the prompt. Existing perturbations and partial decoy schemes lack any guarantee of hiding strength.

## Key Contribution
- **Empirical leakage**: from just the first 32 tokens of a WildChat prompt, OLMoE routing reveals user nationality (69%), sensitive content (79%), and separates medical/coding requests from general ones (99%). Leakage persists during generation and under noisy, single-layer, and identity-free observation.
- **Cheap defenses fail**: routing perturbation costing 30% model loss cuts leakage only a few points.
- **Lower bounds**: any decoy mechanism that contains the real experts reveals some single-expert routing change with advantage at least 1−(m̄−k)/(E−k) (m̄ of E experts executed); requests differing at s routing decisions are distinguished with advantage 1−q^s at coverage q. Uniform decoys attain both bounds — the bounds are tight.
- **Aggregation regime**: observing summed expert loads over B same-population users limits any attacker accuracy to (1+p_B)/2, p_B the largest point mass of Bin(B−1, π) — a cheap privacy regime that holds for any attribute, model, and attacker.
- **Partition theorem**: against a repeatable adversary, every trace mechanism reduces to its induced expert partition, and no partition (post hoc, learned, or batch-load-aligned) hides a strongly routed attribute below full-coverage cost.

## Technical Approach
Formal adversary model over observable execution traces + information-theoretic lower bounds, validated in vLLM. Full coverage (execute all E experts per token) is proven and empirically confirmed to reduce all tested attackers to chance.

## Results (cost of full coverage, vLLM)
- Decoding: 1.3–1.7× at 32–64 experts; 2.6–5.0× at 128; 2.8–5.8× at 256.
- Prefill: 2.8–16×.

## Relevance to Our Domain
As MoE serving spreads across shared/untrusted GPU infrastructure, this is the reference result for reasoning about routing side channels: partial decoys are not a security boundary, load aggregation gives quantifiable privacy for free, and full coverage is the only provably safe mechanism — a direct input to serving-infrastructure threat models and privacy-budget decisions.

## References
- Paper: https://arxiv.org/abs/2612.10721
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.10721

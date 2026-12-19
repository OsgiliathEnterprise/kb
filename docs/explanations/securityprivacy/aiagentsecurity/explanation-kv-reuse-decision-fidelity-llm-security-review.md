---
title: 'Fast but Forgetful: Cross-Agent KV Reuse Breaks Decision Fidelity in LLM Security
  Review'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: Fast but Forgetful: Cross-Agent KV Reuse Breaks Decision Fidelity
  in LLM Security (arXiv:2612.03697)'
source_url: https://arxiv.org/abs/2612.03697
date: 2026-12-03
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Fast but Forgetful: Cross-Agent KV Reuse Breaks Decision Fidelity in LLM Security Review

## Overview
Multi-agent software engineering increasingly splits code generation, review, and validation across specialized agents — which means the same program is often processed in different contexts. Cross-context **KV cache reuse** (e.g., KVCOMM) can cut that redundancy's cost, but this paper shows it does so by silently altering security-critical decisions: a substantial fraction of vulnerability findings disappear, almost always in one direction. Accepted at the NeurIPS 2026 Workshop (AIWILD).

## Problem Statement
Serving stacks optimize aggressively for repeated context: if agent B's prompt overlaps agent A's, reuse A's KV cache instead of recomputing. For ordinary tasks this is a harmless speedup — but when the downstream decision is a *security verdict* (FAIL vs. NOT APPLICABLE), approximation error becomes a safety property. The paper frames cross-agent KV reuse as an **inference-fidelity** problem: hold model, code, prompt, and decoding configuration fixed, and compare approximate reuse against identical-input exact dense inference.

## Key Contribution
- A controlled fidelity study across **533 paired gate-hit executions** spanning three open-weight models.
- Quantification of the cost of KV reuse on security review: how many reports change, which findings are lost or gained, and in which direction.
- Replication with a structurally distinct reuse method (CacheBlend) and validation against externally labeled vulnerabilities (PrimeVul).

## Results
- **KVCOMM** admits 65.8% of validator calls to cache reuse and achieves a mean **2.52× TTFT speedup** — the efficiency win is real.
- But approximate execution changes **40.6–85.7% of security reports** and silences **21.7–89.5% of dense vulnerability findings**, while creating at most 5.3% new findings.
- The failure is **strongly directional**: most suppressed findings transition from FAIL to NOT APPLICABLE — the cache does not produce random noise, it systematically *softens* verdicts.
- **CacheBlend**, a structurally different KV-reuse method, reproduces the same decision-deviation pattern — this is a property of approximate cross-context reuse, not one implementation's bug.
- On PrimeVul, both mechanisms suppress dense detections corresponding to **externally labeled vulnerabilities** — i.e., real bugs go unreported.

## Relevance to Our Domain
A concrete counterexample to "KV reuse is just an optimization" in agent pipelines:

1. **Security validation gates must run on exact inference.** If a multi-agent SE pipeline uses cross-context KV sharing, the validator stage is where fidelity matters most — and it is exactly where reuse changes verdicts, directionally toward NOT APPLICABLE.
2. The directional FAIL→NOT APPLICABLE bias means cache reuse *looks* like cleaner code (fewer findings) while actually hiding vulnerabilities — a silent false-negative source for any automated security review.
3. Pairs with the KB's LLM-serving notes on KV-cache economics: the savings are real, but they should be priced against decision fidelity in safety-relevant stages, not just latency.

## References
- Paper: https://arxiv.org/abs/2612.03697
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.03697

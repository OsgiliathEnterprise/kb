---
title: 'Private in Isolation, Revealing in Sequence: Privacy Games for Multi-Turn
  LLM Prompts'
diataxis: Explanation
domain: security-privacy
topic: llm-privacy
source: 'arXiv: Private in Isolation, Revealing in Sequence: Privacy Games for Multi-Turn
  (arXiv:2612.07555)'
source_url: https://arxiv.org/abs/2612.07555
date: 2026-12-07
keywords:
- knowledge-base
- llm-privacy
- security-privacy
- explanations
---
# Private in Isolation, Revealing in Sequence: Privacy Games for Multi-Turn LLM Prompts

## Overview
A user asking a medical LLM about a condition can make every individual prompt look harmless while the **sequence** pins down the diagnosis. Existing defenses — sensitive-word removal, single-turn formal privacy mechanisms — treat prompts in isolation and cannot bound this *session-level* leakage. This paper formalizes the problem as a privacy **game** and gives the first mechanisms with whole-session leakage guarantees for multi-turn LLM prompting.

## Problem Statement
People converse with LLMs over many turns about sensitive topics (medical conditions, legal disputes, workplace problems). Each prompt drawn alone reveals little; together they reveal a **fixed secret**. Question: how much can *any* mechanism limit what a whole session reveals, and can a mechanism that optimizes one turn at a time come close to that limit?

## Key Contribution
- Formalization as **fixed-secret sequential obfuscation**: at each turn, a mechanism releases a prompt drawn from a public candidate set; an adversary who knows the mechanism observes the full sequence and updates its belief about the secret. The objective bounds session-level, not per-turn, leakage.
- **Globally optimal mechanism** — provably optimal but complexity grows exponentially with the number of turns (unusable in practice).
- **Sequential mechanism** — optimizes one turn at a time, practically deployable, only locally optimal, but the authors **prove its per-turn constraints imply a lower bound on the adversary's final error** over the whole session.

## Technical Approach
The privacy guarantee covers the mechanism's *selection* among public candidate prompts (what to reveal/rephrase each turn), not the underlying data release. The sequential mechanism's per-turn optimization composes into a session-level adversary-error floor, which is what makes greedy, deployable prompting defenses theoretically defensible rather than heuristics.

## Results
Evaluated on **biomedical and legal QA** tasks: the sequential mechanism keeps a Bayes-optimal adversary close to the **prior floor** (i.e., barely better than guessing blind), improves the privacy-utility tradeoff over simple rewrites and single-constraint mechanisms, and lands within a few percent of the globally optimal mechanism's utility cost.

## Relevance to Our Domain
Most KB privacy notes (membership inference, extraction, cache side channels) attack a *single* interaction or model artifact. This is the session-level complement: for agent and chat products handling sensitive topics, per-turn filters are provably insufficient, and deployment should consider sequence-aware obfuscation with an error-floor guarantee. Useful threat-model input for any multi-turn assistant or agent-memory privacy design.

## See Also
- `security-privacy/llm-privacy/reference-membership-privacy-preference-post-training.md`
- `security-privacy/llm-privacy/explanation-statistical-training-data-auditing-llms.md`

## References
- Paper: https://arxiv.org/abs/2612.07555
- PDF: https://arxiv.org/pdf/2612.07555
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.07555

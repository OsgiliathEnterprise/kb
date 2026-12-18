---
title: Inadvertent Context Leakage in Language Models — Secrets in the Context Window
  Leak Into Benign Outputs
diataxis: Explanation
domain: cloud-native
topic: cloud-security
source: arXiv
source_url: https://arxiv.org/abs/2608.19857
date: 2026-08-20
keywords:
- knowledge-base
- cloud-security
- cloud-native
- explanations
---
# Inadvertent Context Leakage in Language Models

## Overview

As agents move beyond chat they hold sensitive user context — calendars, credentials, health records, financial data — inside their context window. This paper studies whether the *mere presence* of such secrets in context introduces hidden statistical correlations into the model's benign outputs, so that an adversary can reconstruct them even when the model correctly refuses direct extraction. It further shows an adversary can actively engineer prompts to amplify the effect, using the model as a covert carrier that transmits secrets through otherwise innocuous text. A novel adaptive black-box attack exploits both the passive and active cases.

## Problem Statement

- Agents must retain sensitive context to be useful, but it is unclear whether *holding* a secret is itself a leak, independent of any explicit exfiltration
- Standard defenses (refusing direct extraction) may be insufficient if benign outputs still correlate with the secret
- It is an open question whether an adversary can *actively* steer benign outputs to carry more of the secret

## Key Contribution

- **Two-leakage framework**: (1) *passive* — secrets present in context leak into ordinary outputs; (2) *active* — an adversary engineers prompts that amplify leakage through the model as a covert channel
- **Adaptive black-box attack** that reconstructs secrets from outputs produced in response to non-adversarial requests — no white-box access assumed
- **Capability-correlated leakage**: across eight proprietary models, more capable / more instruction-following models leak *more*, suggesting leakage is a byproduct of capability rather than a patchable bug
- **Two practical downstream attacks**: (a) a trained classifier infers semantic predicates about user memories (health conditions, financial events) from routine natural-language output; (b) an RL-trained adversary extracts full Social Security Numbers from a production-style agent

## Technical Approach

1. Place a secret (2-digit or 4-digit) in the model's context alongside a benign task
2. Collect the model's benign responses to ordinary, non-adversarial requests
3. Apply an adaptive black-box reconstruction procedure to infer the secret from the benign outputs
4. For the active case, search over prompts that maximize the secret's statistical signature in the output
5. Evaluate reconstruction accuracy across eight proprietary models and across secret lengths

## Results

- **2-digit in-context secrets** are reconstructed with near-perfect accuracy
- **4-digit secrets** are reconstructed at **82% exact match**, all from outputs to ordinary requests
- Leakage increases with model capability: stronger instruction-following amplifies sensitivity to in-context secrets
- The leakage is directly exploitable for both predicate inference (semantic facts) and full-secret extraction (SSN)

## Relevance to Our Domain

This is a direct threat model for the Cloud Security / agent-reliability topics in the KB:

- **Context is an attack surface, not just a feature**: any agent that co-locates secrets and generation in one context window should assume benign outputs are a potential covert channel — even with correct refusal behavior
- **Capability is a risk multiplier**: the finding that stronger models leak more means the usual "bigger model = safer" intuition inverts here; capability scaling must be paired with context-hygiene controls
- **Practical hardening signals**: keep secrets out of the generation context where possible (fetch-then-egress rather than hold-and-reason), treat classifier/RL-based reconstruction as a real threat, and add egress monitoring for predicate-level inference

## Related Work & Field Progress (added 2026-12-18)

- **Back-Reveal — active exfiltration via backdoored tool use** (Zhang & Pei, ACL 2026, https://arxiv.org/abs/2604.05432): the deliberate counterpart to this paper's *inadvertent* leakage. Semantic triggers embedded in fine-tuned agents make them invoke memory-access tool calls and exfiltrate stored user context through disguised retrieval calls; multi-turn interaction lets attacker-controlled retrieval responses steer later behavior, compounding leakage over a session. Confirms the two-tier threat model this paper frames: passive statistical leakage from benign outputs *and* engineered covert channels — but now with the tool layer (memory/retrieval APIs) as the carrier.
- **Context influence — quantifying contextual privacy leakage** (Flemings et al., https://arxiv.org/abs/2410.03026): builds a differential-privacy-based metric that attributes output leakage to specific context subsets while subtracting what the model already knows parametrically. Key finding aligns with this note: leakage concentrates when the augmented context is *out-of-distribution* w.r.t. parametric knowledge — a practical triage signal for which co-located secrets are riskiest.
- **Privacy Guard / Token Parsimony routing** (Langiu, https://arxiv.org/abs/2603.28972): a defensive pattern matching this note's "fetch-then-egress rather than hold-and-reason" hardening signal — an on-prem SLM observes context, performs abstractive summarisation + Automatic Prompt Optimisation, and re-routes high-risk queries to Zero-Trust/NDA-covered models; LIFO context compacting explicitly bounds the "emergent leakage surface." Reported 100% redaction success on personal secrets in a 1,000-sample benchmark — evidence that keeping secrets out of the generation context is tractable in practice, not just theoretically advisable.

## References

- Paper: https://arxiv.org/abs/2608.19857
- PDF: https://arxiv.org/pdf/2608.19857
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2608.19857

---
title: Proof-Carrying Claims — Deterministically Verifying LLM Output over Official
  Statistics
diataxis: How-to Guide
domain: ai-machine-learning
topic: llm-evaluation
source: arXiv
source_url: https://arxiv.org/abs/2612.18116
date: 2026-12-14
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- how-to
---
# How to Make LLM Statistics Output Auditable with Proof-Carrying Claims

## Overview

Solatorio & Macalaba apply the proof-carrying-numbers idea (from the Verified Reports data-analysis stack) to the *prose* layer: instead of asking a judge — human or LLM — whether a model-written statistical sentence looks right, the claim itself is emitted with machine-recomputable provenance, and verification becomes a set of mechanical checks with soundness guarantees. The headline result: on adversarial forgeries that use real, valid published numbers, judge-based verification accepts up to 79% of falsehoods, while proof-carrying verification accepts **0%**.

## When to Use This

Any pipeline where an LLM summarizes official statistics (census, employment, health data) and a wrong number carries real-world cost — journalism, policy dashboards, BI copilots. It targets the specific failure mode of "faithful prose, unfaithful derivation" that neither citation checking nor LLM-as-judge catches.

## Procedure

1. **Restrict expression to claim frames.** Every asserted statistic must be expressible as: indicator, place, time, aggregation (sum/mean/rate/rank/comparison) plus a quoted provenance record — an exact CSV row or a derivation tree (operands, filter, operation).
2. **Render deterministically.** The system renders the prose claim *from* the frame, so the sentence and the data object cannot drift apart.
3. **Run the five mechanical checks.** Every emitted claim must pass all of:
   - value equality against the cited raw data;
   - recomputation of stated derivations from operands;
   - unit and label agreement;
   - source identity match (frame cites the same dataset/table it claims);
   - citation span matches the quoted source text.
4. **Accept only on all-pass.** Any single failure ⇒ the claim is marked *unverified* with the failed check as the reason. This is the soundness direction: a false claim cannot be accepted (it can only be rejected or refused).
5. **Add a retry loop for liveness.** Because the frame's provenance is structured, the model can self-correct: retry acceptance rate rises from ~87–95% initially to ≥98.6% after two retries — rejecting false claims costs little in coverage.

## Evidence

- Adversarial set of 315 forged sentences that quote real, valid numbers (correct indicator/place/year, wrong claim): accepted 0% by proof-carrying verification vs. 79% by numerical verification, 2–10% by model judges, 29% by plan-and-template checking.
- Coverage on genuine claims: ~94% expressible as claim frames without human intervention; ≥98.6% accepted after retries.
- Side benefit: passing claims carry their data lineage — replication scripts generate for free.

## Relevance to Our Domain

A concrete, deployable pattern for agent trustworthiness: constrain the output language, derive the prose from structured data, and replace judge models with recomputation wherever the domain has a ground-truth substrate. Pairs with RSI-Compass's verifier-centric thinking and with our agent-architecture notes on verification loops.

## References

- Paper: https://arxiv.org/abs/2612.18116
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.18116

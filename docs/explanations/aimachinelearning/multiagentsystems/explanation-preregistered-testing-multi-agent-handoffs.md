---
title: What Survives Preregistered Testing in Multi-Agent Handoffs?
diataxis: Explanation
domain: ai-machine-learning
topic: multi-agent-systems
source: 'arXiv: What Survives Preregistered Testing in Multi-Agent Handoffs? (arXiv:2612.04274)'
source_url: https://arxiv.org/abs/2612.04274
date: 2026-12-03
keywords:
- knowledge-base
- multi-agent-systems
- ai-machine-learning
- explanations
---
# What Survives Preregistered Testing in Multi-Agent Handoffs?

## Overview
A user tells an assistant that a one-week delivery delay is acceptable, or a packaging change — but not both. An orchestrator splits the request across parallel subagents; each part passes its own checks, yet the merged plan can break the rule: **accepted, but wrong**. This preregistered study tested which handoff designs actually keep such cross-cutting requirements intact — across 8,000+ workflows, nine models, and seven hash-frozen experimental layers, scored exactly with no LLM judge.

## Problem Statement
Multi-agent decomposition is often justified by quality or parallelism gains, but requirement integrity at handoffs is hard to verify: each subagent sees a slice of the request, and the merger may never re-read it. The paper asks which interface choices — visibility, handoff form, merge-time rereading — reliably preserve user requirements across task sets, using preregistration to avoid post-hoc selection of favorable results.

## Key Contribution
- **Seven preregistered (hash-frozen) layers** (v3–v9): including two fresh-root replications, a random-effects meta-analysis, and a final replication on five new models — with exact scoring and no LLM judge anywhere in the pipeline.
- Systematic variation of three handoff factors: whether subagents see the **full request or a brief**; whether they return **summaries or structured records**; and whether the **merger rereads the request**.
- A replication on five new models (including two GPT-6.1 tiers) with formal equivalence tests, not just significance tests.

## Results
- **No interface effect held up across task sets.** Rereading at merge helped Qwen3-8B on the original tasks (+5.6 points, Holm p = 0.028) but not on fresh tasks (+2.4, p = 0.44). Visibility and handoff-form effects varied strongly across three task sets (I² = 86% and 87%).
- **Two early effects were instrument artifacts**: empty summaries, and an orchestrator that answered the task itself instead of delegating.
- In the replication, every interface contrast (visibility, rereading, handoff form) stayed within **±10 points** for the GPT-6.1 tiers, gpt-oss-20b, and Gemma-4-12B; only GLM-4.7-Flash differed, and only where its outputs hit the length limit.
- **The single-agent baseline won on cost**: a single agent reading the whole request was the cheapest design for every model, never dominated on quality or cost, and with GPT-6.1 cost under a fifth of any parallel design.

## Practical Takeaways (from the paper)
1. Start from a **single context** reading the full request; treat parallel handoff designs as something to justify per workload, not a default.
2. If you do split work, test handoff designs on **many task sets** — effects that appear on one set frequently vanish on fresh tasks (high I² heterogeneity).
3. Guard against instrument artifacts: verify subagents actually delegate and produce non-empty handoffs before trusting any measured effect.

## Relevance to Our Domain
Direct evidence for the KB's multi-agent architecture coverage: it quantifies the "accepted but wrong" merged-plan failure mode that orchestrator/subagent designs invite, and shows requirement-preservation gains from interface choices are fragile across task distributions. Complements the signed-requirement-manifests note (handoff integrity by construction) — here the question is whether *any* handoff interface reliably preserves requirements at all, and for most models tested, the honest answer is "not measurably."

## References
- Paper: https://arxiv.org/abs/2612.04274 (50 pages, 5 figures, 34 tables)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.04274

---
title: 'One Bad Apple Spoils the Bunch: Tracing and Repairing Stealthily Poisoned
  Memory in LLM Agents'
diataxis: How-to Guide
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: One Bad Apple Spoils the Bunch: Tracing and Repairing Stealthily Poisoned
  (arXiv:2612.13381)'
source_url: https://arxiv.org/abs/2612.13381
date: 2026-12-09
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- how-to
---
# One Bad Apple Spoils the Bunch: Tracing and Repairing Stealthily Poisoned Memory in LLM Agents

## Objective

Respond to a **long-term memory poisoning** incident in an LLM agent: a single stealthily poisoned memory entry is enough to flip downstream agent behaviour, yet the victim agent cannot tell which memory corrupted it — the agent reasons over its *aggregated* memory state, and a harmful decision may depend on long-range dependencies across many entries. The paper (MemSurgeon framework) gives the trace-and-repair procedure.

**Authors**: Xianglin Yang, Yufan Sheng, Hongji Yu, Yufan Zhu, Shuai Shao, Kongming Liang, Zhanyu Ma. arXiv:2612.13381, 8 Dec 2026, cs.CR.

## Incident Model

- Attacker injects **one** poisoned memory entry (a "bad apple") into the agent's persistent memory.
- Detection signals exist at the output level (harmful behaviour observed) but give **no clue about which memory entry is responsible**.
- Naive repair — deleting every memory entry with a high individual influence score — fails, because harm emerges from *combinations*, not single entries.

## Procedure (MemSurgeon's Four Stages)

1. **Probe memory influence.** For each memory entry, estimate its causal effect on the agent's harmful outputs — a per-entry influence signal.
2. **Form groups via influence-aware clustering.** Cluster entries by their influence profiles so that entries that act together end up in the same group.
3. **Attribute with a joint influence criterion.** Score *groups*, not just individual entries, using a joint-influence criterion that captures combinatorial harm missed by pointwise ranking.
4. **Localize, repair, and verify.** Within the top-ranked groups, localize the actual poisoned entries, remove/repair them, and verify that the agent's original (benign) behaviour is restored.

## Validation

- **Benchmarks**: LoCoMo and MemSafety.
- **Result**: consistently high localization accuracy for the poisoned entries while **preserving agent utility** — the repair does not lobotomize the agent's legitimate memory.

## Verification Checklist

- [ ] Harmful behaviour reproduces before repair (baseline confirmed).
- [ ] After removal of localized entries, benign behaviour is restored (post-repair test passes).
- [ ] Utility metrics on unaffected tasks unchanged (no over-deletion).

## Relevance to Our Domain

Persistent agent memory (RAG stores, scratchpads, learned preferences) is becoming standard in our agent infrastructure; this is one of the first papers to treat memory poisoning as an *incident-response* problem — trace, attribute, repair, verify — rather than only prevention. The influence-aware grouping step is the transferable core idea: audit combinations, not individual entries.

## References
- Paper: https://arxiv.org/abs/2612.13381
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.13381
- Related in vault: [A Write-Path Reconciliation Leak in Shared Agent Memory](../../../explanations/securityprivacy/aiagentsecurity/explanation-write-path-reconciliation-leak-shared-agent-memory.md), [SRGuard](howto-srguard-step-by-step-reasoning-guard-ipi.md)

---
title: Justification Ledgers — Truth Maintenance for LLM-Supported Dialogue Edits
diataxis: How-to Guide
domain: ai-machine-learning
topic: agent-architecture
source: arXiv
source_url: https://arxiv.org/abs/2612.18963
date: 2026-12-14
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- how-to
---
# How to Keep Dialogue State Consistent After Edits with a Justification Ledger

## Overview

When a user corrects something mid-conversation ("actually I meant Thursday, not Wednesday"), every downstream belief derived from the old value becomes suspect. "Keep the Receipts" (Chen, Wu, Zhang, Sahu) adapts classical **truth maintenance systems (TMS)** to LLM agents: each state edit carries a machine-readable *justification record*, and a ledger plus dependency tracking lets the agent find and repair exactly the conclusions that depended on the retracted fact — instead of re-running the whole context or silently keeping stale beliefs.

## When to Use This

- Task-oriented dialogue or agent systems that maintain structured state (slots, plans, tool results) across many turns.
- Any agent with persistent memory where corrections, cancellations, or preference changes must invalidate derived state.
- Situations where full-context re-derivation is too expensive per correction.

## Procedure

1. **Decompose state into atomic claims.** Represent working state as individually addressable items (slot values, plan steps, tool-derived facts) rather than free text.
2. **Attach a justification record to every edit.** When the agent derives or adopts a claim, log *why*: which turn(s), tool outputs, or prior claims justified it. This is the "receipt" — the record that later enables dependency resolution.
3. **Maintain a dependency graph (TMS core).** Justifications form edges: when claim A supports B and B supports C, retracting A marks B and C as *believed-in doubt*.
4. **On correction, retract at the source and propagate.** A user edit invalidates the base claim; walk the dependency closure and either (a) auto-repair conclusions with remaining justifications, or (b) queue them for user confirmation when no independent support exists.
5. **Evaluate with post-edit probe questions.** Build the benchmark style: ground dialogues in a fixed schema (the paper uses Schema-Guided Dialogue), inject edits, then probe downstream questions whose gold answers depend on the edited fact. Score post-edit accuracy and revision cost separately — an agent that repairs by brute-force re-derivation scores the same accuracy at far higher cost.

## Expected Results

- Post-edit answer accuracy above memory-augmented baselines that lack explicit justification tracking.
- Revision cost (tokens/latency per correction) substantially lower than full-context re-processing, since only the dependency closure is touched.

## Pitfalls

- **Unaddressable state**: if claims are embedded in prose, steps 2–4 fail — the ledger needs atomic items.
- **Orphaned justifications**: justifications must be versioned with the turn that produced them, or repairs cannot distinguish "stale" from "already corrected."
- Accuracy and revision cost must both be tracked; optimizing one hides regressions in the other.

## Relevance to Our Domain

Directly applicable to agent-memory layers in our agent-infrastructure notes: the justification ledger is the missing consistency primitive for long-running agents with tool results and plans — the same failure mode shows up as "agent keeps acting on the cancelled booking."

## References

- Paper: https://arxiv.org/abs/2612.18963
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.18963

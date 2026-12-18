---
title: Agent Memory Auditing — Occurrence Contracts and Storage Audits for Lossless
  Memory Plugins
diataxis: How-to Guide
domain: ai-infrastructure
topic: agent-infrastructure
source: 'arXiv: Lossless Is Not a Benchmark Score: An Occurrence Contract and Storage
  Audit for Agent Memory (arXiv:2612.25039)'
source_url: https://arxiv.org/abs/2612.25039
date: 2026-12-18
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- how-to
---
# Auditing Agent Memory — From "Lossless" Claims to a Machine-Checkable Occurrence Contract

*Editorial note (2026-12-18): re-grounded against the arXiv v1 text after an audit; an earlier version described a corpus-wide audit of 84 artifacts with fabricated statistics. The paper is a rigorous single-system audit (the authors' own LCM-X plugin).*

## Overview
Ryan (author of LCM-X) attacks the most overused claim in agent-memory products — "lossless storage" — from the hardest angle: a memory plugin **inside another agent's harness does not own the transcript**; the host replays, retries, merges and restarts it. The paper gives (a) a definition of *one message occurrence*, (b) a **retention contract** stated over it, and (c) a **storage audit of the plugin's store against the host's transcript**, applied to LCM-X (the authors' Lossless Context Management plugin for Hermes Agent) through v0.30.4.

## The Occurrence Contract (retention half of losslessness)
- **Each occurrence in the host's transcript is stored.**
- **A replay creates none** (no duplicate/silent copies).
- **Doubt favours a marked copy** (fail visible, never silently dropped).
- Some cases stay explicitly open — the contract is honest about scope.

## Procedure (How-to Audit Your Own Memory Plugin)
1. **Define one occurrence** of a message, precisely enough to count it in the host transcript (the hard part: what identifies an occurrence — timestamp/message id or lack of them).
2. **Audit store against host transcript**: for every final-transcript row, assert a stored match exists; for every replay/retry/undo, assert no *silent* second copy was created.
3. **Build a stub host that reproduces the nasty cases** (replays, retries, undos, outside deliveries). LCM-X's stub reproduced one known shipped loss: *a changed reply without timestamp or message id was not stored*.
4. **Run chats on a real gateway and count**: in the paper's twelve chats, every final-transcript row had a stored match, but retries/undos/outside deliveries often left *visible* second copies — visible duplicates satisfy "doubt favours a marked copy"; silent drops do not.
5. **Run the storage audit mechanically across versions**: audits of v0.30.4 and v0.30.3 printed FAIL on 3 and 2 row-pairs; a hand check explained all five (host-appended pastes) — i.e., triage FAILs into plugin bug vs host artifact.
6. **Run placebo (A/A′) reruns and check for silent benchmark-harness failures** before trusting any "lossless benchmark score" — and treat benchmark scores as *separate measurements* from durability:
   LCM-X reports LoCoMo category scores (single-hop 84.30, multi-hop 66.31, temporal 79.75, open-domain 64.58) plus LongMemEval and BEAM (100K/10M) runs, but the losslessness claim lives or dies on the storage audit, not the score.

## Results (what the audit method caught)
- One real shipped loss reproduced on a stub host (identity-less changed reply).
- Five FAIL pairs across two releases, fully triaged.
- The headline methodological point: **"lossless" is a storage-side property; benchmark scores cannot substitute for it**.

## Relevance to Our Domain
Directly operationalizes our agent-memory coverage ([[explanation-facts-first-episodic-memory-coding-agents]], [[how-to-semantic-dedup-episodic-memory-replay]]) — the occurrence contract is the missing *verification* step: a checklist any agent-memory component we build or adopt should pass before we call it persistent. Especially relevant since LCM-X is a memory plugin for Hermes Agent, our own harness class.

## References
- Paper: https://arxiv.org/abs/2612.25039
- Related: explanation-facts-first-episodic-memory-coding-agents, how-to-semantic-dedup-episodic-memory-replay

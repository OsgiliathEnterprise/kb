---
title: 'LEDGER: Auditable Agent Memory Under Change'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: LEDGER: Auditable Agent Memory Under Change (arXiv:2611.20927)'
source_url: https://arxiv.org/abs/2611.20927
date: 2026-12-16
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# LEDGER: Auditable Agent Memory Under Change

## Overview

Agent memory systems are usually evaluated on **fixed histories**, scoring only final answers. Real deployments are messier: facts change, sources disagree on reliability, and users ask the agent to forget things. **LEDGER** is a memory layer where the LLM only *proposes* facts, and **explicit deterministic rules** decide which value is current, which source to trust, and what to delete — making the memory auditable and deletable by construction.

## Design Spec

| Element | Mechanism |
|---|---|
| Fact proposal | Language model proposes candidate facts |
| Currency / trust / deletion | Explicit rules (not the LLM) decide current value, trusted source, and deletions |
| Provenance | Each fact keeps its **source** and the **time interval** during which it held |
| LEDGER+EP fallback | Search over raw conversation turns for questions the ledger doesn't cover; those turns are **scrubbed on deletion** |
| Operating modes | *Fallback* (EP used only when ledger misses) and *augment* (EP always adds evidence) |

## Evaluation Setup & Results

Baselines: no memory, full-history replay, retrieval over raw transcripts, Mem0 — same answering model and prompt. Benchmarks: a synthetic multi-session coding-agent workload (author-built) + a 210-question LongMemEval subset. Both the **evidence** sent to the model and the answer are scored.

| Metric | LEDGER+EP | Best baseline |
|---|---|---|
| Coding workload accuracy (5 dev seeds, fallback) | **94.3%** | 82.1% (full replay) |
| Coding workload accuracy (5 held-out seeds) | **91.1%** | 83.3% (full replay) |
| LongMemEval accuracy (augment mode) | **74.8%** = full replay | 74.8%, but at **1% of its context cost** |
| Deletion compliance (fact-described deletion requests) | **No deleted value reached evidence in any evaluated probe** | — |

## Known Limitations

- The coding workload is synthetic and author-built.
- On LongMemEval, differences between the strongest systems fall within confidence intervals.

## Relevance to Our Domain

Long-running coding agents need memory that survives fact changes *and* honours forget requests (compliance, secrets). LEDGER's division of labour — LLM proposes, deterministic rules dispose — is a reusable architectural pattern for auditable memory, and its deletion-testing protocol (score the evidence, not just the answer) is a good evaluation practice to copy.

## Deletion Mechanics (enriched 2026-12-16)

- **Routing:** a deletion request maps to affected slots via source event ids → router-mapped description → any slot named outright in the description. A missed slot is treated as a privacy failure, hence the triple safeguard.
- **Ledger erase:** every entry/dispute/unconfirmed value recorded up to the request is erased (past values included); each affected slot keeps a **tombstone without its value**. The extractor is never shown an erased record again; post-deletion restatements open a new entry.
- **Episode scrubbing (Ledger+EP):** removes every event behind an erased value, every turn mentioning it, turns that name the deleted slot or the request's entities, and blocked events cannot be re-ingested after a crash.
- **Honest gap:** a trusted turn whose value the extractor missed and which names neither the slot nor an erased value survives in the episode store — and deletion does not reach earlier snapshots, response caches, or run logs (a deployment must clear those separately).
- **Baseline leakage under description-only deletion:** full replay leaked the deleted value into evidence in 46 probes (repeated to user in 4); transcript RAG in 39; Mem0 in 18/17. LEDGER and LEDGER+EP leaked in **zero** probes.
- **Cost:** LEDGER write ≈ 49.5 milli-$ per history vs Mem0's 161 (~3×); LEDGER+EP augment injects ~1,087 tokens vs 108k for full replay.

## Landscape: Agent-Memory Forgetting Literature

- **Bemula** (arXiv:2610.18052) — first dedicated memory-unlearning benchmark: 50 multi-session dialogues, 135 forget requests, 1,742 test questions. Headline negative result: **no evaluated system passes >1.5% of forget requests end-to-end** — context that makes LEDGER's zero-leak result notable. https://arxiv.org/abs/2610.18052
- **PyRAMIND** (doi:10.1145/3799682.3840047) — same "deterministic maintenance, LLM only at ingest/answer" philosophy: closed-form arithmetic over embeddings for consolidation/forgetting; replayable transitions; 0.93 LongMemEval-S at 1.4k LLM tokens/turn.
- **ForgetEval / control-plane placement** (arXiv:2606.15903) — shows *where* the LLM sits in the mutate path shapes failure modes; production memory failures are predominantly **forgetting** failures (GDPR-deleted records resurfacing), not recall failures.

## References

- Paper: https://arxiv.org/abs/2611.20927 (cs.MA, cs.PF, cs.SE — Islam, Shuvo, Waseem, Abrahamsson)
- Bemula benchmark: https://arxiv.org/abs/2610.18052
- ForgetEval placement study: https://arxiv.org/abs/2606.15903
- PyRAMIND: https://dl.acm.org/doi/10.1145/3799682.3840047
- Related: `explanation-lemmalog-datalog-memory-for-llm-agents.md`, `explanation-anti-persistence-agent-memory.md`, `explanation-claude-unified-memory-architecture.md`

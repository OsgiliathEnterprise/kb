---
title: 'When Knowledge Goes Stale: Evaluating and Repairing Externalized Knowledge
  in GUI Agents under Environment Drift'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: When Knowledge Goes Stale: Evaluating and Repairing Externalized Knowledge
  (arXiv:2612.11614)'
source_url: https://arxiv.org/abs/2612.11614
date: 2026-12-07
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# When Knowledge Goes Stale: Evaluating and Repairing Externalized Knowledge in GUI Agents under Environment Drift

**Authors**: Jinmyeong An, Solee Im, Seonjeong Hwang. arXiv:2612.11614, Dec 2026.

## Overview
WebArena-Drift is a controlled diagnostic benchmark for a specific weakness of memory-augmented GUI/web agents: knowledge distilled from past trajectories becomes **stale and actively misleading** when the environment's UI or workflows change. The paper pairs the benchmark with **MemoryRepair**, a targeted maintenance procedure, and answers three questions: does drift stale the memories, does that hurt agents, and can targeted repair recover the utility.

## Benchmark Specification (lookup)
| Property | Value |
|---|---|
| Base environment | 4 standalone WebArena apps: shopping, shopping_admin, gitlab, reddit (WebArena-Lite split: 526 train / 129 eval tasks) |
| Drift mechanism | Controlled changes to UI elements and workflow transitions via a JSON **drift manifest** applied by a Playwright init script |
| Drift scale | 20 targeted UI elements/site → **80 drift rules total** (20/site), ranked by how many retrieved memories cite each element |
| Feasibility guarantee | Tasks remain solvable after drift (drift ≠ impossible); same tasks, DBs, and evaluators in E₀ and E₁ |
| Backbones / memory | Gemini-2.5-Flash and Gemini-2.5-Pro; ReasoningBank-style memory extraction from training trajectories |
| Key measured staleness | MSR ≈ **25.9%** (Flash) / **23.1%** (Pro) of pre-drift memories judged stale after drift |
| Key measured effect | Memory utility (MU = SR with memory − SR no-memory) falls from **+6.2→+3.1 pp** (Flash) and **+5.4→−3.9 pp** (Pro) — memory can become actively harmful post-drift |

### Drift operators
- **UI grounding drift** — *rename*: replace the visible/accessible label with a function-preserving alternative (e.g. "View All" → "Browse All").
- **Workflow transition drift** — *menu indirection* (target moved into a newly created "More actions" menu), *existing-menu injection* (target moved into an existing dropdown), and *confirmation insertion* (click now requires confirming a prompt). All preserve the original action's effect but change the interaction sequence.
- Elements are tracked as `(site, page type, role, label)` from E₀ accessibility trees; each manifest rule is also rendered into a natural-language **UI change log** used as ground truth for staleness judging.

### Metrics
- **MSR (Memory Staleness Rate)**: an LLM judge marks a memory stale if its guidance conflicts with the UI change log; judge validated against human annotations of all 526 Flash memories — **96.8% agreement, Cohen's κ = 0.917**.
- **MU (Memory Utility)**: success-rate gain over the memory-free baseline *in the same environment* (drift itself can change task difficulty).

## MemoryRepair Procedure (as evaluated)
Failure-driven, online loop over test episodes in E₁:
1. **Execute** with the retrieved memory; an LLM **Autoeval** judges task success.
2. **Diagnose**: on failure, an LLM **Memory Tracer** decides (Yes/No) whether the retrieved memory actually contributed to the failure — repair triggers only on failure AND tracer=Yes (task failure ≠ memory staleness).
3. **Selective repair**: re-explore the implicated memory's original source training query in E₁ *without memory guidance*, and update only that memory; updates apply to **subsequent** episodes (the failed task is not rerun, its trajectory is not stored).

Reported effects (Flash / Pro):
- MSR drops **25.9%→20.5%** / **23.1%→20.3%**.
- MU recovers **+3.1→+10.1 pp** / **−3.9→0.0 pp** (gains of 7.0 / 3.9 pp over unrepaired).
- Repair triggers on **24.8% / 19.4%** of episodes; repaired entries are later retrieved in 9.3% / 8.5% — retrieval of a repaired entry is necessary but not sufficient for aggregate lift (e.g. Pro Shopping: 15.6% occurrence, zero lift).

## Design Rationale
Uncontrolled environment change is the natural enemy of trajectory-reuse memory: the agent cannot tell "my memory is wrong" from "I executed it badly". WebArena-Drift isolates this by mutating interfaces/workflows while preserving task feasibility, so any success drop attributable to memory content is attributable to staleness. Note that always disabling memory is not the answer: pre-drift, memory-augmented ReasoningBank reached 61.2% SR vs 55.8% memory-free (+5.4 pp).

## Limitations (author-stated)
- Scope: 129 tasks / 4 sites; may not represent real-world web diversity.
- Controlled, predefined operators may miss gradual/permission-related production changes.
- MemoryRepair still trails **full memory rebuild** — its win is achieving most of the recovery at substantially lower maintenance cost.

## Relevance to Our Domain
The evaluation companion to our agent-memory notes (E2Mem, Leto, contradiction-judge auditors, route-to-remember): it supplies hard numbers (≈25% staleness post-drift, and memory flipping from +6 pp to −4 pp utility) and, more importantly, an actionable stance — **memory validation and maintenance must be budgeted alongside memory accumulation**. Two transferable designs: (1) the drift-preservation template for regression suites (change UI, keep feasibility, keep a machine-readable change log as judge ground truth); (2) the failure-attribution gate (Autoeval + Memory Tracer) so repair budgets are spent only on memories actually implicated in failures.

## References
- Paper: https://arxiv.org/abs/2612.11614
- Full text: https://arxiv.org/html/2612.11614
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.11614

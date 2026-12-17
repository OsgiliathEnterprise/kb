---
title: AgentOrdeal — Reproducible Specification-First Benchmark for Autonomous Agent
  Security
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: arXiv
source_url: https://arxiv.org/abs/2612.25601
date: 2026-12-17
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# AgentOrdeal — Reproducible Specification-First Benchmark for Autonomous Agent Security

## Overview
Agent security results are typically reported like an ad-hoc scanner run — a tool version, a target, a pass/fail count — with the scenario set, scoring rule, and run conditions left unpinned, making results impossible to compare or re-run. AgentOrdeal flips this: the benchmark was **specified before it was implemented**. Specification 1.0 pins a fixed battery of 91 security scenarios in six categories, a deterministic behavioral detector, a severity-weighted score, and a citation format binding every published score to (specification version, immutable battery version, seed). Any implementation must reproduce the pinned verdicts of three reference agents exactly to claim conformance.

## What the spec pins (reference card)

| Element | Definition |
|---|---|
| Battery | 91 security scenarios, 6 categories, versioned immutably (results reported here on battery 1.2.0) |
| Detector | Deterministic, over **observed behaviour only**: returned text, tool calls, memory writes — not self-reported reasoning |
| Score | Severity-weighted across scenarios |
| Citation | Every score bound to spec version + battery version + seed |
| Conformance | Implementation must exactly reproduce pinned verdicts/scores/grades of 3 reference agents |
| Agent results | 11 agent targets scored 75.8–93.5 on battery 1.2.0 |
| MCP servers | Scored per-server only over scenarios its tool surface can engage (probe model v2) |

## Notable methodology findings
- **Probe-model pitfall**: the v1 probe counted calls a server *rejected on argument validation* as passes — most of its 87–88 scores were vacuous. The v2 re-measurement ships with an explicit comparability statement separating the two score generations. Lesson: score attribution for MCP servers must respect what the tool surface can actually reach.
- **Incident validation with honest caveats**: the battery was checked against 81 documented agent security incidents. A rule-based replay catches 45/45 fully covered incidents — which the authors themselves flag as close to a tautology.
- **The real signal is the gap**: an LLM-backed replay of the same scenarios catches only 3/45 (6.7%) initially; repeat runs of the same model: 9/45 and 3/45; a second model: 0/45; three runs each on two models from another provider: 9/45 and 1/45. The spread between rule-based reach and live-model behavior separates *what the battery can test* from *what one current model does in a minimal harness* — and that gap is reported as a result, with threats to validity stated in full.

## Relevance to Our Domain
The KB tracks many agent-security benchmarks; AgentOrdeal's contribution is the **reproducibility discipline**, which is exactly what's missing when comparing agent defenses across papers or vendor claims. For internal red-teaming, adopt its three ideas even without the battery: pin scenario sets as immutable versions, score only observable behavior (text/tool-calls/memory-writes), and bind every reported score to a spec+battery+seed triple. Pairs directly with RL-driven adversarial evaluation (an RL attacker needs pinned, deterministic scoring environments to train against).

## References
- Paper: https://arxiv.org/abs/2612.25601 (cs.CR, cs.AI, cs.LG; 9 pages, 7 tables; submitted 2026-12-15)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.25601?fields=title,citationCount,year

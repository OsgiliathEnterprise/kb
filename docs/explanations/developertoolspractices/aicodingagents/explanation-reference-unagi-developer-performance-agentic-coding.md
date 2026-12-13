---
title: 'UNAGI: An Operational Framework for Measuring Developer Performance in Agentic
  Coding'
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: 'arXiv: UNAGI: An Operational Framework for Measuring Developer Performance
  in Agentic (arXiv:2612.16094)'
source_url: https://arxiv.org/abs/2612.16094
date: 2026-12-11
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# UNAGI: An Operational Framework for Measuring Developer Performance in Agentic Coding

## Overview
Savelieva, Emmanouilidou, Dickson & Tashev (arXiv:2612.16094, cs.SE/cs.HC) argue that evaluating agentic software engineering must measure **how engineers specify goals, coordinate agents, and verify results** — not just the code an agent emits. UNAGI is an operational framework combining a formal measurement methodology with configurable experimentation tooling for studying developer performance across explicitly specified work contexts.

## Reference: Methodology Components
| Component | What it defines |
|---|---|
| Unit of observation | The measurable event in agentic coding work |
| Context variables | Explicitly specified work contexts for comparison |
| Executable progress criteria | Machine-checkable functional-progress definitions |
| Self vs observed comparison | Perceived effort/sustainable workload contrasted with observed task performance |
| Tracking concurrent work | Behaviour across parallel agent sessions |

## Reference: Tooling Components
Task bundles · concurrent agent workspaces · sequential test-verified milestones · event logging · self-assessment questionnaires.

## Empirical Demonstration
24-participant experiment comparing developers' **perceived sustainable workload** against actual task performance across varying numbers of parallel coding sessions:
- Most participants scored **highest with more simultaneous sessions than they believed they could sustain** without quality loss.
- Self-reported limits varied widely (1 → >10 parallel sessions).
- Conclusion: perceived sustainable-workload limits and short-term output gains are **decoupled** and must be evaluated separately.

## Study Design & Key Numbers (verified from paper full text, 2026-12-11)
- **Setting**: Microsoft CHISE Lab study (Savelieva/Emmanouilidou/Tashev are Microsoft Redmond; Dickson did this as an Applied Scientist intern at Microsoft, incoming Applied Scientist, also Indiana University). IRB/safety/privacy approval by Microsoft Research Ethics Committee.
- **Context specification**: an experimental context is c = (T, A, I, V, H, n) — task set & repo state, agent/model/tools/autonomy policy, interface & information boundary, verification/reward policy, time budget & stopping rule, number of parallel sessions. Unit of observation is the **participant–block** (24 people × 5 blocks = 120 participant-blocks, 552 participant-tasks).
- **Protocol**: 24 tech participants (10 with 16+ yrs experience), five 12-min blocks at loads of 1/3/4/5/10 concurrent sessions; 3-session block always first as warm-up; bounded Python tasks (games, text processing, data transformation). Agent: GitHub Copilot CLI via internal wrapper, model identifier `claude-opus-4.8` (config record, not guaranteed fixed behaviour).
- **Scoring**: 5 sequential milestones worth 50/40/30/20/10 pts + 25-pt all-complete bonus (175/task); credited only by executable acceptance criteria (local subprocess test runs), never by agent self-claim.
- **Results**: mean block scores 126.9 / 96.5 / 264.4 / 399.4 / 400.2 at loads 1/3/4/5/10. At 10 sessions, coverage drops vs 5 (53.8% vs 80.0%) and pooled productive-task depth falls ~25% (99.8 → 74.5) while total points stay flat — equal totals hide shallower work. Median reported sustainable limit = 3 sessions; median recalled overload onset = 4 (echoing ~4-item working-memory capacity); 16 of 19 numeric respondents scored their highest block total at a load *above* their reported limit. Demand plateaus (~5.2–5.9) after 3 sessions while lost-track keeps rising (1.29 → 5.38) — multiple-resource interference.
- **Caveats the paper flags**: maximum available points scale with n (design biases toward higher loads); warm-up confound at 3; unbalanced block order; short game-like tasks ≠ real project work; "best" session count differs per objective (total points vs points-per-available-task vs perceived quality).

## Relevance to Our Domain
For teams rolling out coding agents, UNAGI supplies a ready measurement vocabulary (units, context variables, executable progress criteria) for internal productivity studies — and a caution: developers' self-assessed parallel-session limits underestimate their effective capacity, so session-count policy should be data-driven, not comfort-driven. Complements benchmark-centric notes where only agent output is scored.

## References
- Paper: https://arxiv.org/abs/2612.16094 (submitted 2026-12-10; DOI 10.48550/arXiv.2612.16094)
- Author context: Microsoft CHISE Lab — https://www.microsoft.com/en-us/research/group/chise-lab/people/

*Source verification (2026-12-11): arXiv abs page and full-text sections II–VI verified; abstract figures (24 participants, 1→>10 session limits) confirmed verbatim. Semantic Scholar API was unreachable at enrichment time — bibliographic data taken from arXiv directly.*

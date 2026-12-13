---
title: 'From Availability to Utility: Auditing Skill Uptake and Conversion in LLM
  Agents'
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: 'arXiv: From Availability to Utility: Auditing Skill Uptake and Conversion
  in LLM (arXiv:2612.01715)'
source_url: https://arxiv.org/abs/2612.01715
date: 2026-12-03
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# From Availability to Utility: Auditing Skill Uptake and Conversion in LLM Agents

## Overview
A controlled audit of what happens between a reusable **skill** being made available to an LLM agent and its guidance actually changing task outcomes. The paper's core claim: *availability is not utility* — the agent must discover the skill, interpret it, and convert it into verifier-accepted actions, and existing benchmarks that hand agents a task-matched skill directly leave this uptake process unobserved.

## Method
A clean availability audit across **87 tasks × 4 model families**, with 348 paired no-skill (NS) / with-skill (WS) outcomes aggregated from **2,088 primary runs plus 1,044 diagnostic runs**. The design measures four things: task performance, trajectory-level engagement with the skill resource, failure mechanisms after skill exposure, and execution cost.

## Key Findings
| Metric | Value |
|--------|-------|
| Pass rate (NS → WS) | 32.2% → 42.0% |
| Fail→pass transitions / regressions | 57 / 23 |
| Unchanged pairs | 77.0% |
| Model-specific pass-rate gains | 3.4–21.8 pp (only one model family shows a statistically detectable improvement) |
| WS cells that inspect the skill resource | 44.5% |
| WS cells that read SKILL.md | 43.4% |
| WS cells that execute or import provided code | **9.2%** |

- **Discovery and conversion both constrain utility.** Less than half of with-skill runs even look at the resource, and only 9.2% run the bundled code — most "skill" value flows through reading prose instructions, not executing artifacts.
- **Controls isolate the mechanism.** Neither a bare hint nor a bare skill package helps on its own; adding an explicit instruction to *read* the skill yields **+18.4 pp** over the package alone.
- **Doc-only engagement is the sweet spot.** Of 39 post-read recoveries, 84.6% come from reading documentation rather than executing code, and this mode has the strongest benefit-to-harm profile.
- **Post-read failures are semantic, not infrastructural.** The remaining failures (including all 12 regressions) are dominated by semantic errors, incomplete artifacts, and output-contract violations — not tooling or environment breakage.
- **Efficiency trade-offs are model-dependent** — the cost of skill uptake varies across the four families.

## Practical Takeaways for Skill Authors and Platform Builders
1. Measuring "skill available" is not a complete measure of "skill useful" — evaluation should trace the path from resource discovery to verifier-accepted execution and report its cost.
2. Skills whose value depends on code artifacts will mostly be ignored unless the agent is prompted to read/execute them; prose-first skills convert better in current model behavior.
3. Skill packages can *regress* performance (23 regressions here) — semantic mismatches between skill guidance and task contracts are the main failure mode.

## Relevance to Our Domain
The KB already tracks agent-skill lifecycle concerns (stale skills, energy smells, natural-language skill optimization). This audit supplies the missing empirical layer: quantified uptake/conversion rates that explain *why* many published skills show no measurable effect in agent benchmarks — the guidance never gets read or converted.

## References
- Paper: https://arxiv.org/abs/2612.01715
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.01715 (indexed, 0 citations as of 2026-12-03)

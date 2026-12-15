---
title: 'Auditing the Winner: Critic Disagreement Adds Little to Silent-Failure Detection
  in SWE Agents'
diataxis: Explanation
domain: software-engineering
topic: ai-assisted-dev
source: 'arXiv: Auditing the Winner: An Upper Bound on What Critic Disagreement Adds
  Beyond the Selector on SWE-Agent Trajectories (arXiv:2612.22849)'
source_url: https://arxiv.org/abs/2612.22849
date: '2026-12-15'
keywords:
- knowledge-base
- ai-assisted-dev
- software-engineering
- explanations
---
# Auditing the Winner: Why Ensembles of Critics Don't Catch Silent Agent Failures

*Joseph Morante. arXiv:2612.22849 (cs.SE), submitted 2026-12-14. Data & pre-registration: https://github.com/morantejr/silentfail-bench*

## Overview
A common safeguard for multi-attempt coding agents is "best-of-N with a scorer": the agent tries a task several times and a reward/scoring model picks the trajectory to commit. This pre-registered study audits those committed picks against the repos' real test suites and finds two uncomfortable numbers — **35% and 45% of committed trajectories on two SWE benchmarks were silent failures** (agent claimed done, scorer agreed, tests failed) — and then tests the popular intuition that *disagreement among a panel of critics* can flag them. It largely cannot.

## Problem Statement
Silent failures are the highest-cost failure mode of coding agents: confident, scorer-approved, test-failing code that gets committed. If independent critics score the winning trajectory very differently, that variance "should" be a red flag. The paper poses this as a falsifiable, pre-registered hypothesis measured against executed tests as ground truth, rather than as folklore.

## Key Contribution
- Ground-truth audit of *committed* (not candidate) agent trajectories: silent-failure rates of 35% (SWE-Bench-style Verified) and 45% (Multilingual), with the scorer endorsing each failure.
- A pre-registered negative result: critic-panel disagreement ranks failures at AUROC ≈ **0.508/0.565** — coin-flip territory — and added to the scorer's score it changes detection by −0.076/−0.022, all intervals covering zero. The most generous pooled upper bound on any gain is +0.12 AUROC.
- A positive control that inverts the intuition: a **single strong judge's own score**, added after the fact, lifts detection by **+0.17 AUROC** pooled; adding disagreement on top of that judge *lowers* it. The critics' judgments carry signal; their variance does not.

## Technical Approach
Methodologically the note-worthy part: pre-registered primary design with dated amendments, evaluation restricted to trajectories the production scorer actually committed, ground truth from executed test suites, and explicit framing of the null as "failure to detect a gain" (upper bounds +0.25/+0.18 per benchmark; +0.12 pooled) rather than proof of absence. The comparison is structured as an increment over the selector's own score — the only decision rule an agent harness actually deploys — so the question is answered at the level of actionable system design.

## Results & Implications
- Do not build agent quality gates on ensemble *variance*; it is not an effective alarm for silent failure.
- Do route a single strong judge over committed trajectories; its calibrated score measurably improves failure detection.
- Best-of-N pipelines need verification-grade gates (execute the real test suite) rather than more judges: 35–45% of scorer-approved commits failing tests means the selector itself is the weak link.

## Relevance to Our Domain
Direct fit for our AI-assisted-development and agent-verification notes: it constrains the design space for coding-agent harnesses (CI gates, self-certification checks, multi-agent review) with a rare pre-registered, test-grounded result — and a lesson in epistemic hygiene (upper bounds ≠ absence of effect) that our verification-evaluation notes should cite when assessing agent QA claims.

## References
- Paper: https://arxiv.org/abs/2612.22849
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.22849 (not yet indexed at time of writing — paper is &lt;24h old)
- Reproduction data: https://github.com/morantejr/silentfail-bench
- Related KB notes: verification-evaluation notes (developer-tools), agent trace diagnostics

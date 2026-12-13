---
title: 'Automated Diagnosis and Repair of Failing Tests in Continuous Integration:
  A Production System'
diataxis: How-to Guide
domain: developer-tools-practices
topic: cicd-patterns
source: 'arXiv: Automated Diagnosis and Repair of Failing Tests in Continuous Integration:
  (arXiv:2612.14604)'
source_url: https://arxiv.org/abs/2612.14604
date: 2026-12-10
keywords:
- knowledge-base
- cicd-patterns
- developer-tools-practices
- how-to
---
# Automated Diagnosis and Repair of Failing Tests in Continuous Integration: A Production System

## Goal
Run an LLM-based test-repair pipeline in production CI that (a) fixes failing end-to-end tests, (b) keeps humans in the review loop, and (c) *statistically confirms* each fix instead of trusting a single green run — the key weakness of industrial reports that merely count merged fixes.

## Context
For an intermittent (flaky) test, one passing run after a fix is weak evidence. The system (Atlow, Gruenbaum, Itzahary, Atlow, Natanzon) was deployed on a monitored production pipeline and tried to repair **441 distinct failures** (one test × one error each).

## Procedure
1. **Diagnose with confidence gating.** An LLM agent diagnoses each CI failure and *states its confidence*. Only confident diagnoses proceed — this filters noise before expensive work.
2. **Independent repair + PR.** A commercial coding agent checks each confident diagnosis and opens a pull request for **human review** (fixes are never auto-merged).
3. **Merge.** Engineers merge the PRs they accept — product-code changes included (76 of the merged PRs changed product code, not just tests).
4. **Statistical confirmation.** After merge, a statistical rule tracks the test's later runs and confirms the fix only once the test passes **enough subsequent runs without reproducing its original error**. Fixes awaiting enough runs remain in a pending state; re-appearance of the original error flips them to "failed again."

## Observed Outcomes (production numbers to calibrate against)
- 441 distinct failures attempted → 280 PRs opened → **186 merged** (covering 220 distinct failures).
- Rule verdicts: **154 confirmed, 18 failed again, 48 still needing more runs**.
- Among fixes whose test ran ≥100 more times: original error returned in only **3.0%** of those cases.
- Median failure rate of touched tests fell from **5.8% → 1.6%** after merge.
- Cost: **$3.30 per diagnosis run**, **$20.96 per merged PR**.

## Checklist Before Adopting
- [ ] Require the diagnosing agent to emit calibrated confidence; gate on it.
- [ ] Separate diagnoser from repairer (independent agent performs/validates the fix).
- [ ] Human review on every PR; no auto-merge.
- [ ] Implement post-merge statistical confirmation with an explicit pending state — never count a flaky-test fix as done after one green run.
- [ ] Budget per-run and per-merge costs (order of magnitude: a few dollars per diagnosis, tens per merged fix).

## References
- Paper: https://arxiv.org/abs/2612.14604 (cs.SE, cs.AI; 10 pages)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.14604

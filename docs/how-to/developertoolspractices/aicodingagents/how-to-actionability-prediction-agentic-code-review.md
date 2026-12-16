---
title: Actionability Prediction for Agentic Code Reviews — From OSS to Industry
diataxis: How-to Guide
domain: developer-tools-practices
topic: ai-coding-agents
source: 'arXiv: Actionability Prediction for Agentic Code Reviews — From OSS to Industry
  (arXiv:2612.24188)'
source_url: https://arxiv.org/abs/2612.24188
date: 2026-12-16
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- how-to
---
# Actionability Prediction for Agentic Code Reviews — From OSS to Industry

## Overview
Agentic reviewers (the ones that post thousands of comments on your PRs) produce far more findings than developers act on. This ICSE-SEIP experience report from Atlassian + researchers measures what actually happens to those comments — 10,000 from open-source projects and 12,000 from Atlassian internal repositories — and shows how to build a quality-gate model that filters non-actioned comments while keeping nearly everything developers would act on.

## Problem Statement
Review comment volume scales with agent capability, but the bottleneck moved: developers ignore most AI comments, and there was no review-time signal for which comments will be acted on. Two questions follow: what fraction of agentic review comments get actioned, and can actionability be predicted well enough to gate them?

## Key Contribution
- **Empirical actionability rates**: 32.8 %–52.2 % of comments with definitive labels are actioned; responses frequently land *outside* the reviewed code location, so comment-to-fix attribution must be semantic, not positional.
- **LLM-based semantic linkage** method used to connect comments to later commits at scale.
- **Fine-tuned models ≈ zero-shot LLMs** on prediction quality, but with fewer false alarms — the practical argument for small local predictors in CI.
- **Prediction-based quality gateways**: the best gateway retains 95.2 % of actioned comments while filtering 22.3 % of non-actioned ones (random OSS test splits, under a 95 % validation-recall policy).

## How-To (Procedure)
1. Collect historical review comments and link each to subsequent commits with an LLM-based semantic linkage method (do not match on file/line — developers fix elsewhere).
2. Label comments actioned / non-actioned; discard comments without a definitive outcome signal.
3. Train two predictor families: a fine-tuned classifier and a zero-shot frontier LLM; compare precision/recall, weighting false alarms heavily (each false alarm burns developer trust).
4. Choose operating point by *retention of actioned comments* — the paper caps the policy at 95 % validation recall; then measure non-actioned filtering at that recall.
5. Deploy as a gateway before posting: comments predicted non-actionable are suppressed or down-ranked, actioned-predicted comments pass through.
6. Validate the transfer gap: models trained on OSS data behave differently on internal repositories — re-calibrate on your own corpus before gating.

## Results
Retention/filtering pair of 95.2 %/22.3 % on OSS splits; fine-tuned models match zero-shot LLMs with generally fewer false alarms; documented lessons for transferring models from open-source to industrial settings.

## Relevance to Our Domain
For teams running coding agents with review automation, this is a concrete recipe against "AI comment spam" in CI: treat review-comment triage as a recall-constrained classification problem, prefer fine-tuned small models in the pipeline, and re-calibrate between OSS-trained and internal distributions. Pairs with SWE-Gate (functional tests insufficient) and Auditing-the-Winner (critic disagreement bounds).

## Ecosystem Context (added 2026-12-16)
The paper's 32.8–52.2 % actioned rate sits consistently with the 2026 wave of agentic-review-impact studies, and they sharpen the "what predicts actionability" question this paper gates on:

- **"Go Home Copilot, You're Drunk" (arXiv:2607.21997)** — first large-scale resolution study: 54,791 comments from Copilot/Cursor/Codex/Devin/Claude across 342 Python repos. Resolution varies strongly by agent (Copilot 72.9 %, Cursor 67.2 %, Codex 54.8 %) and core developers absorb most design/evolvability feedback while peripheral developers handle functional defects. The single strongest predictor of resolution: **an inline code suggestion** (75.5 % vs 64.6 % useful rate; OR ≈ 1.62) — long comments and mere issue-stating explanations predict *non*-adoption. Top non-adoption reasons: incorrect suggestions and intentional design decisions (the latter 72 % from core devs — a project-context gap, not a quality gap). Practical implication for the gateway in this note: feature "has inline patch" and "comment length" before training any actionability model.
- **CodeReviewBench (arXiv:2611.26942)** — productizes exactly the labeling signal this paper builds by hand: *revealed developer preferences* (acted-on = useful, ignored = not) mined daily from the public GitHub event stream, 500K+ judged PRs across 18 tools, continuously refreshed; validated against human annotation and an independent offline benchmark. Use it as the eval harness for any actionability predictor before deploying the gate.
- **MSR 2026, "From Industry Claims to Empirical Reality"** — the cost side of the noise problem: CRA-only PRs merge at 45.2 % vs 68.4 % for human-only (23 pp gap) with far higher abandonment; 60.2 % of closed CRA-only PRs had 0–30 % signal ratios and 12 of 13 review agents averaged below 60 % signal. Confirms the paper's premise that gating, not volume, is the bottleneck.
- **TSE 2026, "Does AI Code Review Lead to Code Changes?"** — 22K+ comments, 16 GitHub Actions: concise comments containing code snippets, manually triggered, from hunk-level tools are most likely to produce actual code changes — same direction as the inline-suggestion effect above.

**Field-practice note:** teams report that even at acceptable false-positive rates (~7 %), *volume* drives fatigue dismissals (up to 58 % of dismissals) — the fix shifts from precision tuning to volume control, which is precisely what a 95 %-recall gateway buys.

## References
- Paper: https://arxiv.org/abs/2612.24188
- Developer responses to agent review comments: https://arxiv.org/abs/2607.21997
- CodeReviewBench (revealed-preference benchmark): https://arxiv.org/abs/2611.26942
- CRA signal-to-noise / merge rates (MSR 2026): https://dl.acm.org/doi/full/10.1145/3793302.3793614
- AI review → code changes (TSE 52(7)): https://ieeexplore.ieee.org/document/11495549
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.24188

---
title: LLM Evaluation Discrepancies and How to Prevent Them
diataxis: How-to Guide
domain: ai-machine-learning
topic: llm-evaluation
source: 'arXiv: LLM Evaluation Discrepancies and How to Prevent Them (arXiv:2612.11906)'
source_url: https://arxiv.org/abs/2612.11906
date: 2026-12-10
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- how-to
---
# LLM Evaluation Discrepancies and How to Prevent Them (EvalSpec)

## Overview
Psychias et al. show that a benchmark score means little without the procedure that produced it — and that public sources systematically lose that procedure. They harmonize **46,559 evaluation records** from 12 public sources (7,398 models × 1,954 benchmarks), audit what procedural metadata survives, and propose **EvalSpec**, a minimum reporting specification for benchmark scores.

## Problem Statement
Scores are reproduced, republished, and cited across leaderboards and model cards while the procedures behind them evaporate. Consequence: when two sources disagree — sometimes by **over 30 percentage points** — there is not enough information to explain why. Some reports even reuse scores from elsewhere, manufacturing the appearance of independent measurement.

## Procedure: How to Make Benchmark Scores Interpretable
1. **Harmonize and audit before trusting.** Aggregate the same model-benchmark pairs across sources and inspect what procedural fields each retains. The authors found the most consequential fields are the least documented: **no source records scoring mode as a field, and none of the 10 leaderboard interfaces identifies the evaluation harness**.
2. **Treat cross-source disagreement as a protocol bug, not noise.** Only **0.69%** of model-benchmark pairs appear in more than one source — and most of those disagree. Before concluding a model is better, check whether the procedures differ. Worked example: one leaderboard ranks *fixed answer choices* while the model report scores *step-by-step generated reasoning* — both reproducible, neither measuring the same thing.
3. **Pin the protocol variables that actually matter.** Controlled experiments on GSM8K: **prompt format alone explained 27% of score variance**, while sampling temperature explained **&lt;1%**. Prioritize documenting prompt template, scoring mode, and harness identity over hyperparameters people usually report.
4. **Adopt a minimum reporting spec (EvalSpec).** Record the fields required to interpret and compare a score: model identity/version, benchmark version, scoring mode, evaluation harness, prompt format, and provenance (original measurement vs reused number). Treat a score missing these fields as unverifiable.
5. **Guard against score laundering.** Track provenance so reused numbers cannot masquerade as independent measurements.

## Results / Evidence Base
- 46,559 records, 12 sources, 7,398 models, 1,954 benchmarks harmonized.
- Documented discrepancies up to >30 pp on identical model-benchmark pairs; GSM8K variance decomposition (prompt format 27%, temperature &lt;1%).
- Deliverable: EvalSpec minimum reporting specification.

## Relevance to Our Domain
This is the governance companion to our evaluation-methods shelf (paired comparisons, anytime-valid inference, verification transport). For a KB that publishes benchmark claims, EvalSpec supplies the citation-hygiene rule: quote a score only with its scoring mode, harness, and prompt format — or mark it unverifiable.

## References
- Paper: https://arxiv.org/abs/2612.11906
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.11906
- Related: [[explanation-verification-transport-llm-agent-evaluation]], [[explanation-preregistered-check-weight-edit-vs-thinking-mode]]

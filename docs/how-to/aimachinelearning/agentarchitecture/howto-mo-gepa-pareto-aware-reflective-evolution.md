---
title: 'MO-GEPA: Pareto-Aware Multi-Objective Search in Reflective Text Evolution'
diataxis: How-to Guide
domain: ai-machine-learning
topic: agent-architecture
source: arXiv
source_url: https://arxiv.org/abs/2612.41428
date: 2026-12-24
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- how-to
---
# MO-GEPA: Pareto-Aware Multi-Objective Search in Reflective Text Evolution

## Overview
MO-GEPA extends GEPA's reflective prompt optimization to settings where accuracy and inference cost compete. It keeps several Pareto-optimal prompts instead of collapsing the search into one winner, and uses a diversity-aware archive to retain useful accuracy-cost trade-offs. The method is relevant to agent and LLM pipelines where a cheaper prompt may be preferable even when it is not the most accurate one.

## Problem Statement
Single-objective prompt search can produce a prompt that optimizes task score while ignoring serving cost. At the same time, keeping every non-dominated candidate can make the archive large and duplicate the same trade-off. A practical optimizer therefore needs both reflective text mutations and a way to preserve diverse, compact fronts.

## Key Contribution
- Combines reflection on execution feedback with Pareto-aware candidate selection.
- Adds a diversity-aware archive rather than retaining the full candidate-pool front.
- Evaluates three MO-GEPA variants against MO-CAPO and NSGA-II-PO on three tasks and two open-weight models.
- Reports compact archives, better hypervolume, and test-set non-domination for selected prompts.

## Technical Approach and Procedure
1. Define task performance and inference cost as separate objectives on a dataset.
2. Evaluate candidate prompts and maintain a Pareto front of accuracy-cost trade-offs.
3. Select a parent candidate with a Pareto-aware rule, then use execution feedback to reflect on failures and propose a textual mutation.
4. Prune the archive by diversity while monitoring the front's hypervolume.
5. Select prompts for test evaluation and compare accuracy, cost, and hypervolume against single-objective and multi-objective baselines.

## Evaluation Protocol
The experiments use Qwen3-30B and Mistral-3.2-24B on AG News, GSM8K, and Subj. Each task has 300 training/development instances and 500 held-out test instances; results are reported over three seeds at a 7.5M-token optimization budget. The diversity-aware archive uses normalized RMS distance with epsilon 0.05 and does not admit a candidate dominated by an existing archive member.

## Results
- All three MO-GEPA variants improved noisy R2 and optimistic/pessimistic hypervolume over MO-CAPO and NSGA-II-PO in five of six model-dataset settings.
- The diversity-aware archive retained 36% fewer prompts than the full candidate-pool front while preserving 99.2% of its training-set hypervolume on average (at least 96.1%).
- Selected prompts remained non-dominated on test data in 12 of 18 runs for D-MO-GEPA (A), compared with 9 of 18 for D-MO-GEPA (P) and 7 of 18 for P-MO-GEPA.
- D-MO-GEPA (A) had the smallest or tied-smallest training front in five of six settings.
- Taking the highest-accuracy prompt from each front reached accuracy within 0.03 of single-objective GEPA at 2.3–9.2× lower inference cost.

## Relevance to Our Domain
This is a concrete procedure for optimizing agent prompts when quality and latency or token cost must be considered together. The archive design also offers a useful pattern for maintaining a small portfolio of acceptable harness configurations rather than one brittle optimum.

## References
- Paper: https://arxiv.org/abs/2612.41428
- HTML: https://arxiv.org/html/2612.41428
- PDF: https://arxiv.org/pdf/2612.41428
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41428

## Grounding
Checked on 2026-12-26 against the arXiv abstract and HTML full text, including the evaluation protocol and archive diagnostics. The prior Semantic Scholar citation lookup returned HTTP 403 for this paper.

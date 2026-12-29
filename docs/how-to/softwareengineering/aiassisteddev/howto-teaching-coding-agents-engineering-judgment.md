---
title: Teaching Coding Agents Engineering Judgment
diataxis: How-to Guide
domain: software-engineering
topic: ai-assisted-dev
source: 'arXiv: Teaching Coding Agents Engineering Judgment (arXiv:2612.42393)'
source_url: https://arxiv.org/abs/2612.42393
date: 2026-12-25
keywords:
- knowledge-base
- ai-assisted-dev
- software-engineering
- how-to
---
# Teaching Coding Agents Engineering Judgment

## Overview
The paper investigates whether reinforcement learning can teach coding agents behaviors surrounding the code itself: questioning ambiguous requirements, addressing implied cases, completing the whole task, and reporting only what was actually checked. It uses expert-written rubrics and transcript-level grading as training signals rather than relying only on hidden tests.

## Problem Statement
Passing tests is an incomplete measure of engineering quality. A senior engineer may detect a requirement that was never confirmed, recognize an implied edge case, or avoid declaring completion before verification. These behaviors are difficult to capture with a reward based solely on whether the final patch passes.

## Key Contribution
- Builds training tasks around failures observed in real agent runs and pairs them with hidden, expert-written rubrics.
- Uses an agentic grader that reads the complete transcript and can inspect and execute code.
- Converts criterion-level verdicts into a severity-weighted rubric reward.
- Tests whether the resulting judgment transfers to external benchmarks graded by hidden tests or verifiers.

## Technical Approach and Procedure
1. Construct single-request tasks on real codebases, with each task centered on an observed agent failure and an expert rubric.
2. Train with reinforcement learning using an agentic grader that evaluates the full trajectory, not just the final code.
3. Inspect and run code where needed, assign a verdict to every rubric criterion, and aggregate those verdicts with severity weights.
4. Apply forty updates to a rank-32 LoRA adapter on GLM-5.3.
5. Evaluate the adapted model on sudo L7 and on Terminal-Bench 4 and DeepSWE.

The dataset contains 2,209 tasks across 73 codebases, with 1,838 tasks prepared for training.

## Results
- sudo L7 pass@1 rises from 14.4% to 30.3%.
- Terminal-Bench 4 rises from 34.8% to 59.1%.
- DeepSWE rises from 66.9% to 75.2%.
- On 57 paired Terminal-Bench 4 tasks, the trained model newly passes 17 and newly fails one; the abstract reports an exact McNemar p-value of 0.00014.
- The largest reported gain occurs on the benchmark furthest from the training distribution, suggesting transfer beyond the training tasks.

## Relevance to Our Domain
This is a concrete recipe for rewarding process and engineering judgment in coding agents. It complements test-based evaluation with rubric rewards over transcripts and gives a useful baseline for studying whether verification behavior can be trained rather than only prompted.

## References
- Paper: https://arxiv.org/abs/2612.42393
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.42393

## Grounding
Checked on 2026-12-29 against the arXiv abstract page and API record. The procedure and metrics are reported by the paper; the note does not independently reproduce them. Citation-impact and related-work lookups were unavailable.

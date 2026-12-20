---
title: "Beyond Fixed Rubrics — LLM-Written Per-Problem Verifiers for Math Diagram Evaluation"
diataxis: Explanation
domain: AI & Machine Learning
topic: LLM Evaluation
source: "arXiv"
source_url: "https://arxiv.org/abs/2612.28801"
arxiv_id: "2612.28801"
date: 2026-12-20
keywords:
- knowledge-base
- LLM Evaluation
- AI & Machine Learning
- explanations
- LLM-as-judge
- programmatic verification
- diagram generation
- benchmark design
visibility: public
---

# Beyond Fixed Rubrics: An LLM-Written Per-Problem Verifier for Math Diagrams

## Overview
Evaluating geometry/scientific **diagram generation** forces a choice between two broken options: LLM-as-judge scoring, which is flexible but suffers systematic bias and miscalibration, or programmatic verifiers, which are reliable but **brittle** — their hard-coded rubrics cannot generalize across problems. This paper proposes a third way: the "fixed-rubric assumption" (one verification logic per figure type) is *released* in the task specification, allowing the evaluator itself to be **generated per problem**.

## Problem Statement
Text-to-diagram models can now render complex figures, but evaluation lags. Fixed rubrics over-constrain verification (each new figure type needs new code); LLM judges over-relax it (scores drift with prompt, model, and mood). There was no middle tier with *problem-adaptive yet programmatic* checking.

## Key Contribution
- **Release the fixed-rubric assumption** from the task specification, shifting verification from subjective judgment to a **problem-specific executable verifier**.
- **Two-stage framework**: (1) an **LLM-writer** generates a per-problem verifier — a program that decides correctness; (2) the generated verifier scores candidate diagrams deterministically.
- **Iterative, execution-grounded verifier-generation pipeline**: verifiers are refined against actual execution feedback rather than accepted on first output — closing the loop that makes generated verifiers trustworthy.

## Technical Approach
For each benchmark problem, the LLM-writer receives the problem specification and emits checking code (constraints, geometric relations, quantity assertions). The pipeline then executes the candidate verifier, feeds failures back, and revises until the verifier behaves consistently — effectively applying the coding-agent "write → run → repair" pattern to the *evaluator* rather than the solution. Scoring remains programmatic (reproducible, auditable) while rubric authorship scales (no per-figure-type hand-coding).

## Relevance to Our Domain
- **LLM evaluation methodology**: a template for moving any subjective-judge benchmark toward programmatically auditable grading — applicable beyond diagrams (e.g., code-gen test synthesis, agent output checking).
- **Agent workflows**: the execution-grounded generate–repair loop for verifiers is the same loop as CI-driven code agents, applied to evaluation infrastructure — relevant to the KB's AI-assisted-development coverage.
- **Benchmark integrity**: per-problem verifiers resist the reward-hacking patterns that generic rubric judges enable.

## References
- Paper: https://arxiv.org/abs/2612.28801
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.28801 (arXiv API metadata verified; Semantic Scholar rate-limited at run time)
- Related in KB: `explanations/aimachinelearning/llmevaluation/`

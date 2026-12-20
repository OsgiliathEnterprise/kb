---
title: CodeVerifier — Generative Verification as RL Reward for Coding Agents
diataxis: Explanation
domain: ai-machine-learning
topic: agent-training
source: 'arXiv: CodeVerifier: Generative Verification of Evolving Code States (arXiv:2612.29253)'
source_url: https://arxiv.org/abs/2612.29253
date: 2026-12-18
keywords:
- knowledge-base
- agent-training
- ai-machine-learning
- explanations
---
# CodeVerifier — Rubric-Conditioned LLM Critiques as Reward for Agentic Coding RL

## Overview
Agentic coding models need feedback on *intermediate* code states, but test suites only judge the final state. CodeVerifier introduces a **generative verifier**: an LLM conditioned on a rubric produces a structured natural-language critique of a code state, which is converted into an RL reward. Training the coder against these critique-derived rewards improves verified benchmark performance over a test-only reward, without degrading other metrics.

## Problem Statement
RL with verifiable rewards (RLVR) for coding agents relies on unit tests, which are unavailable or meaningless for partial, in-progress code. Sparse terminal rewards give no gradient for the many intermediate decisions (decomposition, tool use, patch placement) that determine an agent's trajectory quality.

## Key Contribution
- A generative verifier formulation: rubric-conditioned critiques → scalar/structured rewards usable inside RL training, applied to both intermediate and final code states.
- A training recipe built on **8,499 synthetic trajectory-level (code state, critique) pairs** with a two-stage training procedure.
- Demonstrated reward-shaping gains on SWE-Bench-Verified using a large MoE coder (Qwen3-Coder-Next-80B-A3B).

## Technical Approach
Synthetic agent trajectories produce diverse code states; a teacher LLM generates rubric-structured critiques (correctness, style, safety, completeness dimensions) which are distilled into the verifier. Stage one trains the verifier to produce calibrated critiques; stage two uses it as the reward model while RL-training the coding policy over multi-turn repo-editing episodes.

## Results
On SWE-Bench-Verified vs a test-only reward baseline: **pass@1 45.0 vs 40.7** and **resolved/correct@1 23.8 vs 19.4**, with no regressions on auxiliary metrics — evidence that learned critique-based rewards can replace missing tests as dense training signal.

## Relevance to Our Domain
Concrete recipe for the KB's agent-training / AI-assisted-dev coverage: when ground-truth tests are missing (internal repos, refactor tasks), rubric-conditioned generative verifiers are a viable dense-reward substitute. Raises the familiar caveat that the reward is model-judged and needs anti-gaming guards.

## References
- Paper: https://arxiv.org/abs/2612.29253 — "Generative Verification of Evolving Code States for Early Feedback" (verified current via SearXNG, 2026-12-19)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.29253
- Related work (RLVR lineage): CodeRL (execution-outcome rewards for code RL); "Verifier-Grounded Agentic RL for Provably Correct Code" (dense reward computed against a live formal verifier — a stricter sibling of the rubric-critique approach)
- Related: explanation-reckless-self-improvement-code-clones.md, explanation-self-evolving-agents-parallel-semantic-verification.md

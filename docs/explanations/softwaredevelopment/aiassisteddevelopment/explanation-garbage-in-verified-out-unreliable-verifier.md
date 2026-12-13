---
title: Garbage In, Verified Out When the Verifier Is Wrong
diataxis: Explanation
domain: software-development
topic: ai-assisted-development
source: 'arXiv: Garbage In, Verified Out When the Verifier Is Wrong (arXiv:2612.05155)'
source_url: https://arxiv.org/abs/2612.05155
date: 2026-12-06
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- explanations
---
# Garbage In, Verified Out When the Verifier Is Wrong

## Overview
Machine-verifiable proofs (Lean, Coq, Isabelle) look like the perfect fitness signal for agentic AI: a verifier replaces unreliable LLM-judged evaluation with a trustworthy mechanical oracle. This paper shows the premise breaks at the boundary: when an agent *authors both the specification and the proof*, a mechanically valid artifact can still be vacuous or semantically misaligned. The "garbage in, verified out" phenomenon — a wrong formalization paired with a trivially checkable proof of it — is a hidden failure mode of AI-generated proofs that no proof checker can catch.

## Problem Statement
Agentic verification pipelines validate proof *correctness* but cannot detect specification errors, vacuous lemmas, or semantic misalignment. The trust boundary of formal methods moves from "is the proof valid?" to "is the formalization the right one?", a question current agentic workflows leave entirely unaddressed.

## Key Contribution
- A systematic analysis of the garbage-in, verified-out failure mode in agent-authored formal artifacts, with a taxonomy of vacuity and misalignment classes (trivially true specs, wrong formalizations, semantically drifting lemmas).
- **VeritasBench**, a 300-task, cross-domain, contamination-controlled benchmark built from peer-reviewed literature, where a task is passed only under a *dual-artifact* protocol: a valid Lean proof of a *human-validated* specification.
- An evaluation harness combining Lean 4, LeanDojo, and an LLM-as-a-judge to assess both proof validity and semantic alignment, evaluated on 13 frontier LLMs.

## Technical Approach
The key methodological move is separating the two artifacts agents tend to conflate. The benchmark fixes human-validated specifications and requires agents to produce proofs against them, then additionally audits agent-authored formalizations for vacuity. Proof checking (Lean 4/LeanDojo) certifies the first artifact; the semantic-alignment harness judges whether the second actually says what the source text says — exposing passes that pure verifier-gated evaluation would score as successes.

## Results
Across 13 frontier models, pass rates under the dual-artifact protocol are far below the success rates reported by prior verifier-gated evaluations — and the gap is not random: it concentrates in *specification errors*, not proof errors. Models routinely produce mechanically valid proofs of the wrong claim.

## Relevance to Our Domain
Any AI-assisted development workflow that gates on a machine-checkable signal (type checkers, test suites, property verifiers) inherits this failure mode: the agent optimizing its own specification will satisfy the checker, not the intent. This is a cautionary design principle for verification-driven coding agents and for evaluation pipelines in the KB's AI-assisted-dev coverage.

## References
- Paper: https://arxiv.org/abs/2612.05155
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.05155

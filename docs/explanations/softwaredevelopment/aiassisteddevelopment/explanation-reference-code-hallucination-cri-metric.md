---
title: 'Measuring the Mistakes: Evaluating Code Hallucinations in LLMs'
diataxis: Explanation
domain: software-development
topic: ai-assisted-development
source: 'arXiv: Measuring the Mistakes: Evaluating Code Hallucinations in LLMs (arXiv:2612.12651)'
source_url: https://arxiv.org/abs/2612.12651
date: 2026-12-09
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- explanations
---
# Measuring the Mistakes — Code Hallucination Taxonomy & the CRI Metric

## Overview

A systematic study of **code hallucinations in LLMs** that (a) measures them across a 4-task × 3-language matrix and (b) introduces the **Code Reliability Index (CRI)** — a task- and language-agnostic metric that quantifies hallucination severity together with overall code quality. Accepted at EACL 2027.

## Experimental Setup (verified against paper)

| Axis | Values |
|------|--------|
| Tasks | Code generation (APPS subset, 500 problems: 250 competition + 250 interview), debugging (CodeEditorBench, 268 instances), refactoring (CodeEditorBench + Refactoring Katas), editing (EditEval) |
| Languages | Python, C++, Java |
| Models (10) | GPT-5, GPT-5-mini, Gemini-2.5-Pro, Gemini-2.5-Flash, Claude-Sonnet-4.5, Llama-3.1-8B-Instruct, DeepSeek-Coder-V2-Lite-Instruct, Phi-4, Qwen2.5-Coder-7B-Instruct, Qwen2.5-Coder-14B-Instruct |
| Taxonomy | Four hallucination types (following CodeHaluEval): mapping, naming, resource, **logic** |
| Metric | **CRI (Code Reliability Index)** — one comparable score across tasks and languages, jointly combining hallucination rate, code quality, and functional correctness; **lower = better** |

CRI construction detail: when a program fails **all** test cases, severity is maximal regardless of implementation quality; quality contributes only to the severity portion not already explained by incorrectness (weight γ = 0.5, with sensitivity analysis in the paper's Appendix G.2).

## Key Findings (lookup)

- **Logic hallucinations dominate**: the majority class in the taxonomy, reaching up to **76.4%** of observed hallucinations (Qwen2.5-Coder-7B-Instruct, Python code generation); Llama-3.1-8B-Instruct hits 73.6% on C++.
- **All other hallucination categories stay at ≤ 20%** each — meaning API/dependency/hallucinated-symbol categories matter much less than silently wrong *logic*.
- **Proprietary vs open-source gap**: GPT-5 keeps logic hallucination rates at ~22% or below across all task×language cells and attains the lowest CRI in every task (Gemini-2.5-Pro consistently close behind). The gap vs open-source is largest for **code generation** and much smaller for debugging/refactoring — an existing implementation as starting point reduces the need for unconstrained generation. Among open-source models, **Phi-4 is strongest** across all tasks; Qwen2.5-Coder-14B is notable in refactoring/editing; Llama-3.1-8B and DeepSeek-Coder-V2-Lite rank weakest.
- **Self-fixing saturates fast**: hallucination rates drop in the first 1–2 iterations (execution-traceback feedback), then plateau. Standard self-fixing cuts hallucinations 30–38% over five attempts for Llama-3.1-8B / DeepSeek-Coder-V2-Lite / Phi-4, but **CoT self-fixing plateaus almost immediately** (2–10%); Qwen models barely improve. Execution feedback alone is insufficient mitigation.
- **Pseudocode probe**: models judge algorithmic *logical correctness* reliably but perform substantially worse at *time-complexity* reasoning (DeepSeek-Coder weakest) — models grasp basics yet fail to satisfy complete requirement sets during generation.
- Aggregate reliability remains **insufficient for critical tasks**: current LLM output cannot be trusted unsupervised in safety-/security-relevant code paths across these task and language settings.

## How to Use CRI

1. Define your task (generation / debugging / refactoring / editing) and language; CRI is designed so scores remain comparable across cells of the matrix.
2. Score candidate outputs for hallucination severity (weighted by the taxonomy, with logic errors carrying the dominant weight) and combine with a code-quality component.
3. Track CRI over model/version changes as a gate before allowing LLM-generated code into critical paths; complement unit-test pass rates, which miss plausible-but-wrong logic (the dominant failure mode).

## Caveats

- Coverage is limited to 3 languages and 4 tasks — do not extrapolate CRI to e.g. systems languages with manual memory management beyond C++ without re-validating.
- Hallucination taxonomies depend on the detector/classifier used; check the paper's classification procedure before adopting the category weights.
- Context: authors note Microsoft/Google executives claim 20–30% of internal code is now AI-generated or AI-assisted, which amplifies real-world impact of these failure rates.

## References

- Paper: https://arxiv.org/abs/2612.12651 (EACL 2027 Main Conference; Kavathekar et al., IIIT-Hyderabad / Adobe Research)
- Code: https://github.com/sri-harini-m/Measuring_the_Mistakes
- Related: [[how-to-prevent-ai-code-hallucinations]], [[explanation-agentware-reliability-correctness-to-consistency]], [[explanation-code-swe-bench-verified-misleading]]

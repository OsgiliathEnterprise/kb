---
title: 'More Than Just a Model: Evaluating the Effect of Agent Harnesses on Safety'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: More Than Just a Model: Evaluating the Effect of Agent Harnesses on
  Safety (arXiv:2612.09954)'
source_url: https://arxiv.org/abs/2612.09954
date: 2026-12-08
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# More Than Just a Model: Evaluating the Effect of Agent Harnesses on Safety

## Overview
Empirical study (2026-12-05) showing that **the agent harness, not just the model, determines observed safety**: the same fixed model (GPT-5-mini) running inside 13 different agent configurations — each with its own tool suite, system prompt, and agentic loop — produced refusal-rate spreads of up to **65 percentage points** on identical tasks. Safety behavior is a property of the *model–harness pair*.

## Problem Statement
Agent safety evaluations vary widely in the harness they place the model in, yet harness design is largely treated as a neutral implementation detail. Consequence: safety results reported without harness specification are neither comparable nor reproducible, and safety evaluations have not systematically examined how much the harness itself drives safety outcomes.

## Key Contribution
- Controlled experiment holding the model fixed (GPT-5-mini) and varying the harness: **13 agent configurations** built independently from combinations of **three tool suites × two system prompts × two loop designs**.
- Evaluated on three safety benchmarks spanning two domains: **ETCR-Red** and **Anthropic's Disallowed Tasks** (cybersecurity) and **HarmBench** (general safety).
- Finding: behavioral variability *within* one model across harnesses is comparable to variability *across* models — and the harness effect is **not explained by tool access alone**; system prompt and loop design also move safety outcomes.
- Conclusion: agent safety should be treated as a property **jointly determined by model and harness**, and the harness must be reported/fixed for results to be meaningful.

## Technical Approach
Factorial harness construction: independent axes (tools, prompt, loop) so each configuration is a distinct (tools, prompt, loop) cell. Identical task sets are pushed through every cell; refusal rates per benchmark compare cells. The 65-pp spread is the difference between the safest and least-safe harness cell on the same model and same inputs.

## Results
- Refusal rates vary by up to 65 percentage points across harnesses for a single fixed model.
- Harness-attributable variance ≈ model-attributable variance.
- No single axis dominates: tools, prompts, and loop design all contribute.

## Relevance to Our Domain
Practical mandate for anyone shipping agents: pin and document the harness in safety reports; A/B the harness as a *safety control surface* (tool allow-lists, prompt, loop termination policy) rather than tuning only the model. Ties to harness hardening as "first line of containment" (arXiv 2612.10171) and harness-conditioned failure concentration (RudderBench, arXiv 2612.09477).

## References
- Paper: https://arxiv.org/abs/2612.09954
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.09954

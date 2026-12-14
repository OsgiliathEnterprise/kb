---
title: 'AtumAI: Agentic Generation of Datacenter Control-Plane Policies'
diataxis: Explanation
domain: cloud-infrastructure
topic: ai-operations
source: arXiv
source_url: https://arxiv.org/abs/2608.02569
date: 2026-08-03
keywords:
- knowledge-base
- ai-operations
- cloud-infrastructure
- explanations
---
# AtumAI: A Principled Framework for Agentic Generation of Datacenter Control-Plane Policies

## Overview

Datacenter efficiency is determined by its control-plane policies — workload placement, resource scaling, power management — and designing these policies is getting harder as hardware-software stacks grow and design spaces become vast and interdependent; prototyping a single policy can take months. AtumAI (from a team including Microsoft Research and University of Arizona authors) attacks the problem with agentic AI, but deliberately fixes the three ways naive "let the LLM design the policy" approaches fail: they are not **formal** (no structured, machine-checkable statement of the problem), not **transferable** (each task solved from scratch), and not **systematic** (an LLM-only candidate generator explores a narrow slice of the design space and settles in local optima). AtumAI compiles a plain-language goal into a formal specification and searches that specification with a hybrid of LLM, diffusion model, evolutionary algorithm, and surrogate model.

## Problem Statement

- Off-the-shelf agentic AI for policy design lacks a *formal* problem statement: without structured objectives, constraints, decision variables, and evaluation methodology, the search has no structure to exploit and hard constraints aren't guaranteed
- Nothing learned on one control-plane task transfers to the next
- LLM-only candidate generation is a weak search operator — narrow exploration, local optima
- Onboarding a new control-plane task today means months of manual engineering

## Key Contribution

- **Datacenter Task Compiler**: automatically compiles a plain-language request into a formal, machine-checkable, *searchable* specification covering objectives, constraints, decision variables, and evaluation methodology
- **Evolutionary Design Discovery Loop**: searches the compiled specification with candidate sources beyond the LLM — a diffusion model, an evolutionary algorithm, and a surrogate model — so the search is systematic rather than LLM-narrow
- **End-to-end autonomy**: from goal statement to a policy that satisfies the request, via propose → test → refine
- **Evaluation on three distinct tasks**: workload placement, resource scaling, and power management — AtumAI-generated policies consistently outperform expert-engineered baselines across all three

## Technical Approach

1. **Compile**: plain-language goal → formal specification (objectives, hard constraints, decision variables, evaluation methodology)
2. **Search**: evolutionary loop over candidate policies; candidate generation mixes LLM proposals, diffusion-model proposals, and evolutionary recombination/mutation; a surrogate model guides evaluation to avoid running the real (expensive) evaluator on every candidate
3. **Verify**: candidates are checked against the formal specification — hard constraints are enforced, not hoped for
4. **Refine**: surviving candidates feed the next generation until the specification is satisfied
5. **Transfer**: the compiled-specification format is task-agnostic, so the pipeline (not the LLM's raw output) carries over across tasks

## Results

- Across all three evaluated control-plane tasks (placement, scaling, power), AtumAI-generated policies consistently outperform expert-engineered baselines
- The paper's claimed reduction: onboarding a new task drops from months of engineering to writing its description

## Relevance to Our Domain

This is a concrete instance of a broader pattern worth tracking: *formal specification as the interface between LLMs and optimization*. The design lesson — don't let the LLM be the search engine; let it be one candidate source inside a systematic loop with formal verification — applies beyond datacenters to any policy/configuration design problem (autoscaling rules, admission control, resource quotas). For cloud infrastructure teams, the "compile the goal, then search" structure is directly reusable even without the full framework: formalizing objectives and constraints before asking an LLM for designs eliminates the two most common failure modes (constraint violations and unsearched design space). The cross-task transfer claim, if it holds, means the amortized cost of a new control-plane policy approaches the cost of writing its specification.

## References

- Paper: https://arxiv.org/abs/2608.02569
- PDF: https://arxiv.org/pdf/2608.02569
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2608.02569

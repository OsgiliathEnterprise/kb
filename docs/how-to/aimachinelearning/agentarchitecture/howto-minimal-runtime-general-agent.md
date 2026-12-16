---
title: Less Is More — Building a Reliable General Agent with a Minimal Runtime
diataxis: How-to Guide
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: Less Is More: Modern General Agent Paradigm with Minimal Runtime Intervention
  (arXiv:2612.24511)'
source_url: https://arxiv.org/abs/2612.24511
date: 2026-12-16
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- how-to
---
# Less Is More — Building a Reliable General Agent with a Minimal Runtime

## Grounding note
*2026-12-16 verification: the "32B open model" experiment claimed in the enricher report appears nowhere in the paper (arXiv HTML full text checked); claims below are restricted to what the paper states.*

## Overview
This paper argues that most framework-level scaffolding around LLM agents — prompt rewriting, forced output parsing, hand-crafted orchestration graphs, heavy tool-call post-processing — has become counterproductive for frontier models. Through a historical analysis of the agent field, the authors show those mechanisms were stopgaps for weak-model limitations, and demonstrate retrospectively — on two real repositories (a multi-user agent runtime: 3,242 commits, 386 PRs, ≈174k lines of Python; plus its 187-commit model gateway) — showing that a *minimal runtime* (the smallest possible intervention between the model and its environment) yields the strongest general-purpose performance, especially in dynamic, stochastic environments.

## Problem Statement
Framework code that intercepts, rewrites, and injects content into the agent loop was inherited from an era when base models could not reliably plan or emit tool calls. As models improve, this scaffolding becomes an under-specified "shadow policy" that overrides the model's own learned behavior, hurting reliability rather than ensuring it.

## How-to: Strip Your Agent Down to a Minimal Runtime
Follow the paper's three design principles as a migration procedure for an existing agent stack:

1. **Identify the three coupling concerns** the paper says a modern runtime must keep:
   - *Context management* — budgeting, compaction, retrieval insertion.
   - *Safety enforcement* — guardrails, permission gates, action validation.
   - *State persistence* — session/trajectory storage and restoration.
   Everything else is a candidate for removal.
2. **Audit every framework hook** against three questions: Is the intervention *minimal* (does it only supply what is needed at that step)? Is it *decoupled* (does it avoid altering other steps)? Is the overall loop *iterative* (does the model stay in control across turns)? Hooks failing these tests — e.g., forced re-planning on schema failure, canned prompt injections after N retries — are deleted.
3. **Return responsibility to the model**: let the model itself detect malformed tool calls, retry, and re-plan, rather than catching and rewriting its output. Verify on dynamic benchmarks (the paper uses stochastic game-style evaluations) that reliability does not regress.

## Why It Works (Evidence)
- **Historical analysis**: the paper traces agent frameworks (ReAct-style scaffolds, orchestration DSLs, output parsers) and matches each mechanism to a specific pre-frontier model limitation that no longer applies.
- 
- **Conclusion**: intervention logic that once compensated for weak models now *reduces* reliability by overriding a stronger learned policy.

## When Scaffolding Still Earns Its Keep
Context management, safety gates, and persistence are precisely the three areas the paper keeps — consistent with our KB's position that permission-flow enforcement and execution-integrity guards are framework responsibilities, while planning and control belong to the model.

## Relevance to Our Domain
A direct design input for agent infrastructure: prefer thin loops, delete bespoke retry/rewrite logic, and re-benchmark after each removal. Cross-link: our notes on agent execution-integrity guards and on framework-level vs model-level responsibility boundaries.

## References
- Paper: https://arxiv.org/abs/2612.24511
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.24511

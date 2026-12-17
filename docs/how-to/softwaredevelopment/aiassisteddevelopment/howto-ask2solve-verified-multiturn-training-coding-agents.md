---
title: Ask2Solve — Turning SWE Benchmarks into Verified Multi-Turn Training Data for
  Clarification-Asking Coding Agents
diataxis: How-to Guide
domain: software-development
topic: ai-assisted-development
source: arXiv
source_url: https://arxiv.org/abs/2612.26814
date: 2026-12-17
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- how-to
---
# Ask2Solve — Turning SWE Benchmarks into Verified Multi-Turn Training Data for Clarification-Asking Coding Agents

## Overview
Coding agents trained on SWE datasets always see *complete requirements upfront*, so they never learn **when to ask the user for clarification** — a glaring gap in real workflows where specs emerge through conversation. Ask2Solve is a pipeline that automatically converts existing single-turn SWE tasks into **verified multi-turn conversations**: the missing requirement is moved into a simulated user who withholds it until asked, while the original verification tests are preserved. Fine-tuning a 92B openPangu MoE model on 9,006 such conversations made the agent ask better *and* solve better — even in fully autonomous settings.

## Procedure (replicate the pipeline)
1. **Take a solved SWE task** with passing verification tests (e.g., from existing SWE benchmark datasets).
2. **Identify a requirement to withhold** — a piece of the issue description that materially affects the implementation.
3. **Move that requirement into a simulated-user policy**: the user persona holds the requirement and only reveals it if the agent asks a question that targets it. Keep the repo's original tests as ground truth, unchanged.
4. **Generate the multi-turn conversation**: the agent attempts the task; the simulated user responds to clarifying questions; the trajectory is accepted only if the agent's final patch **passes the original verification tests** — this is what makes the data "verified" and lets the pipeline scale without human annotation.
5. **Fine-tune on the accepted conversations** to teach clarification-seeking behavior (question timing, plan approval, feedback loops).
6. **Evaluate both interactively and autonomously** — the paper's key check is that collaboration skills transfer to no-user tasks.

## Measured outcomes (92B openPangu MoE baseline → Ask2Solve fine-tune)
- Interactive: asks more clarifications during implementation, follows plan-approval flow more consistently; **SWE-Interact resolution 20.0% → 26.7%**, SWE-Together 12.5% → 14.4%.
- Autonomous (no user): **SWE-Bench Pro 42.8% → 51.6%**, DeepSWE required tests 43.2% → 60.5%; the model also self-verifies its final diffs more often before declaring done.
- Scale: 9,006 verified conversations generated from three existing SWE datasets — no new human-authored tasks needed.

## Why it works
Learning to ask is learned as a *solved-task skill*: because every accepted trajectory ends in passing tests, asking is credited only when it disambiguates toward correct code. The transfer to autonomous tasks (better self-verification, higher resolution) suggests the "what do I not know?" signal learned from user-interaction generalizes to "what should I check before finishing?".

## Relevance to Our Domain
For teams building coding assistants or AI pair-programming workflows, this is a concrete, reproducible data-engineering recipe to reduce wrong-implementation waste: rather than hand-labeling dialogues, convert your existing CI-verified task corpus. It also gives a template for domain-specific agents — any task family with an automatic verifier (IaC fixes, SQL migrations, config patches) can be converted the same way.

## References
- Paper: https://arxiv.org/abs/2612.26814 (cs.SE, cs.AI; submitted 2026-12-16)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.26814?fields=title,citationCount,year

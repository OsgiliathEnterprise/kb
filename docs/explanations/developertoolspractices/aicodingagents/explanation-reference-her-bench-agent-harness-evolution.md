---
title: 'HER-Bench: Can Agents Build and Evolve a Research Agent Harness?'
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: 'arXiv: HER-Bench: Can Agents Build and Evolve a Research Agent Harness? (arXiv:2612.09903)'
source_url: https://arxiv.org/abs/2612.09903
date: 2026-12-06
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# HER-Bench: Benchmarking Agents that Build and Evolve Agent Harnesses

*Haolun Li, Peixuan Han, Jiaxuan You — University of Illinois Urbana-Champaign. arXiv:2612.09903 (cs.CL; cs.SE), submitted 2026-12-06, 20 pages, 12 figures.*

## Overview
HER-Bench (Harness Evolution for Research) measures something meta: can an LLM agent, acting as a *builder*, write and iteratively improve the *executor harness* that drives another LLM agent through research tasks — without ever seeing the evaluation tasks?

## Benchmark Specification
| Property | Value |
|---|---|
| Task source | Reconstructed from 37 ICLR 2025 papers with public code |
| Total tasks | 164 |
| Task types | Literature review, idea/hypothesis generation, CPU experiments, paper writing |
| Builder protocol | Write executor harness from spec (no task access) → evolve over rounds using dev-set evaluation records → self-select best version |
| Held-out set | Built from *different* papers, never seen by the builder |
| Scoring | Deterministic rule-based file checks + LLM judge against task-type rubrics and private reference evidence from the source paper |
| Systems evaluated | 7 builders, each an LLM in its vendor's native agent harness |
| Code & data | Paper says "link withheld for review"; the circulated GitHub URL (kekekawaii2839/her-bench) returned **404 as of 2026-12-09** — not yet released |

## Task Structure & Execution Budgets
- Each source paper yields **up to 5 tasks** across 5 types (icons LIT/Idea/Exp/WT/WF: literature review, idea/hypothesis generation, CPU experiments, method/paper writing, evidence-figure creation); dev/held-out split **by paper**.
- Runs execute in isolated Docker containers with explicit budgets, e.g. a writing task: 1 CPU · 1 GB · 40 min · 10 executor calls · 60 tool calls; a figure task: 2 CPU · 4 GB · 30 min · 12 executor calls · 60 tool calls.
- Deterministic gate first: required files present, output schema/identity/paths, length limits, no source-paper naming, cited files actually produced; then the LLM judge scores 0–4 per dimension (e.g. fidelity/test validity, rigor, execution, conclusion; or fidelity, completeness, comprehensibility, traceability) and the task score is the dimension mean.
- Evolution loop: builder gets **public judge feedback + execution traces of every dev task** back each round, edits the harness, versions H0…H4 under git; selects one version blind to held-out results.

## Builder Lineup (Build–Evolve Index, 0–100)
From Figure 1 (figure text extracted, treat numbers as approximate — verify against paper): GPT-6.1-sol/Codex ≈42, Opus 5.5/Claude Code ≈42, Haiku 5.5/Claude Code ≈36, Kimi K3/Kimi Code ≈29, DeepSeek V4.1-Flash/dsh ≈26, GPT-6 Luna/Codex ≈16, Gemini 3.8 Flash/Gemini CLI ≈10.

## Headline Results
- Every builder's self-selected evolved harness beats its own initial executor harness (H0) on the held-out set.
- Average score rises from **0.54 → 2.08 out of 4** across builders; even the lowest BEI builder improves.
- Quality–cost Pareto frontier plotted as held-out score vs **executor cost per task (USD)** across versions H0–H4 — cheap executor harnesses can sit on the frontier, so harness design, not just model choice, buys the gains.

## When to Use This Note
Reference when designing or evaluating self-improving agent pipelines, meta-agent architectures (agents that author harnesses/scaffolds), or rubric-based evaluation of research automation: it fixes the protocol (dev-set evolution vs. paper-disjoint held-out sets) and provides open tasks and code.

## Relevance to Our Domain
Harness quality — not just model quality — determines agent performance in practice. HER-Bench gives the first systematic instrument for asking whether that harness itself can be authored and improved autonomously, which is central to our notes on coding agents, agent infrastructure, and CI for agent workloads.

## References
- Paper: https://arxiv.org/abs/2612.09903 (v1, 6 Dec 2026; CC BY 4.0)
- Repository: claimed open-sourced but link withheld for review; kekekawaii2839/her-bench was 404 at note-enrichment time (2026-12-09)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.09903
- Related harness-evolution work cited: ADAS-style automated agent design (Hu et al. 2025; Zhang et al. 2025/2026) and prior harness-building benchmarks (Wu et al. 2026; Ursekar et al. 2026; Lu et al. 2026; Ge et al. 2026)

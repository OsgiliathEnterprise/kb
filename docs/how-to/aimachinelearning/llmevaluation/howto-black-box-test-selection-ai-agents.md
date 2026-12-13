---
title: 'Evaluating More with Less: Black-Box Test Selection for AI Agents'
diataxis: How-to Guide
domain: ai-machine-learning
topic: llm-evaluation
source: 'arXiv: Evaluating More with Less: Black-Box Test Selection for AI Agents
  (arXiv:2611.34617)'
source_url: https://arxiv.org/abs/2611.34617
date: 2026-11-28
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- how-to
---
# How to Select Agent Test Cases Black-Box (Evaluating More with Less)

## Overview
Asgari, Olsthoorn, van Deursen & Panichella (arXiv:2611.34617, submitted 2026-11-25) run the **first empirical study of black-box Test Case Selection (TCS) for agentic software systems**. Agentic stacks change constantly (model, prompt, scaffold, tools, environment), so they need repeated regression testing — but full benchmark runs are expensive. Prior TCS work (DNNs, LLM code models) needs model internals, unavailable for proprietary agents. The authors select tasks *without executing the target agent and without past results*.

## Procedure
1. **Treat each benchmark task as a test case.**
2. **Build selection criteria from black-box artefacts only**: task descriptions, metadata, code fragments, and embeddings.
3. **Optionally estimate task difficulty** with (a) heuristic features or (b) **independent LLM-as-judge assessments** — a separate judge model, not the agent under test.
4. **Pick the strategy per objective** — the study's central finding is that *no single strategy dominates* both Success-Rate estimation and early failure detection:
   - **Success-Rate estimation** → adapted black-box regression-testing strategies, best: **Category Partition** (lowest median error on 5 of 10 benchmarks at a 20% task budget).
   - **Early failure detection** → **LLM-as-judge selection**.
5. **Validate on realistic scale**: the study covers **14 selection strategies** (random sampling included among them) **plus a historical-data baseline**, across **10 AI agent benchmarks** with 12–101 agents per benchmark.

## Concrete Numbers
- **GPT 5.2 Codex on SWE-bench Verified**: Category Partition selects **100 instead of 500 tasks**, cutting execution cost from **$225 to $47**, with Success-Rate estimation error of **0.8 percentage points**.
- At the same 20% budget, **LLM-as-judge selection reveals failures in 53.0% of selected tasks vs 27.4% for random sampling** — nearly 2× failure-finding efficiency.

## When to Use
CI for agentic products on proprietary models: cheap task-metadata/embedding features for regression dashboards (SR estimation); a judge model for release-gating failure hunts.

## Deeper Detail (from paper full text, verified 2026-11-28)
- **Problem framing:** each benchmark task is a *test case*, each candidate agent a *system under test*, an unsuccessful task a *failure*. There is no executable test body — the executable procedure is the agent run, and the assertion is the benchmark oracle/success criterion. Selection criteria are re-interpreted over task-side information only: descriptions, benchmark metadata, code snippets, test names, embeddings.
- **Strategy taxonomy (14 primary + 1 baseline):** 7 strategies adapted from black-box regression testing (category partitioning, boundary-value selection, textual-diversity/IR ranking, clustering, adaptive random testing) + 6 novel task-difficulty strategies (2 heuristic-feature, 4 independent-LLM-as-judge) + random sampling = 14; plus **Historical Mid-Range**, a baseline adapted from agent-leaderboard-ranking work that *does* use recorded outcomes of other agents (never the target's).
- **Task budgets evaluated:** 10%, 20%, 50% — not just 20%.
- **Benchmark coverage:** 10 public agent benchmarks spanning repository-level SWE (SWE-bench Verified 500 tasks, SWE-Bench Pro 607, SWE-bench Multilingual), competitive programming, terminal use (Terminal-Bench), tool-using dialogue (τ-Bench), computational reproducibility, general assistant (GAIA), and web browsing (Online-Mind2Web).
- **Second cost case:** DeepSeek V3.2 on SWE-bench Multilingual — Category Partition executes **60 of 296 tasks**, cutting execution cost **~82%, $114 → $20**, again at **0.8 pp** absolute SR-estimation error.
- **Second failure-detection case:** GPT-5 in SWE-agent (250-turn limit) on SWE-Bench Pro — LLM-as-judge selection reveals failures on **91.7% of selected tasks vs 64.5%** for random sampling at the 20% budget (~42% more failures found).
- **Judge-robustness check:** the four LLM-as-judge strategies were re-run with **gpt-4o-mini-2024-07-18** (temperature 0, max 512 output tokens) to control for judge-model choice and possible benchmark contamination.
- All code and results are released for replication (paper states this explicitly).

## Practical Takeaways
1. Pick the selection strategy by *objective*, not habit: Category Partition for cheap CI dashboards, LLM-as-judge for release-gate failure hunts — the study's core negative result is that no strategy wins both.
2. Task-metadata/embedding features need zero agent executions and zero history, so they work for brand-new agent versions (a model/prompt swap invalidates history-based baselines like Historical Mid-Range).
3. A separate judge model must be genuinely independent of the agent under test; report a second judge (as the authors do with gpt-4o-mini) to rule out judge-specific artifacts.

## Relevance to Our Domain
Turns benchmark spending into an engineering decision with measured trade-offs; pairs with Harbor's Oracle/NOP proof discipline ([[tutorial-harbor-coding-agent-evaluation-oracle-nop]]).

## References
- Paper: https://arxiv.org/abs/2611.34617
- Full text: https://arxiv.org/html/2611.34617v1

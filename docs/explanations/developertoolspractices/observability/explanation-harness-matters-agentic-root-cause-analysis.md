---
title: Harness Matters — Code Execution vs Analytical Tools for Agentic Root Cause
  Analysis
diataxis: Explanation
domain: developer-tools-practices
topic: observability
source: 'arXiv: Harness Matters — Code Execution vs Analytical Tools for Agentic Root
  Cause Analysis (arXiv:2612.24182)'
source_url: https://arxiv.org/abs/2612.24182
date: 2026-12-16
keywords:
- knowledge-base
- observability
- developer-tools-practices
- explanations
---
# Harness Matters — Code Execution vs Analytical Tools for Agentic Root Cause Analysis

## Overview
When an LLM agent debugs a microservice outage, who should do the statistical work: the model, driving a Python sandbox over raw telemetry, or the harness, running a proven RCA algorithm and handing the agent structured evidence to audit? This study answers that with a controlled experiment spanning 30 models — 17 local models from seven families plus 13 hosted models from OpenAI and Mistral — on 47 fault-injection cases from three RCAEval microservice systems.

## Problem Statement
Agent benchmarks conflate model capability with harness design. In root cause analysis (RCA), the "division of analytical work" between model and harness is a design choice nobody has evaluated systematically: giving the agent raw data maximizes flexibility but forces it to reproduce statistical machinery; pre-chewing evidence with tools (here, the BARO statistical RCA method exposed only as a metric ranking, final decision withheld) reduces cognitive load but constrains reasoning.

## Key Contribution
- **Three telemetry-access modes compared**: no telemetry; a persistent Python sandbox over raw telemetry; read-only analysis tools exposing BARO's metric ranking without its answer.
- **BARO itself as a non-LLM reference** — so gains can be attributed relative to the statistical baseline, not just between agents.
- **Trajectory-level analysis** of tool use, code execution and decisions, not just final accuracy.
- **Core finding**: agent performance cannot be attributed to model capability alone — how analytical work is split between model and harness is itself a first-class design variable that should be benchmarked.

## Technical Approach
Each model × mode combination runs the same 47 injected faults across three microservice testbeds (RCAEval). The sandbox mode keeps state across exec calls (a notebook-like loop over raw metrics/logs); the tool mode returns ranked anomaly evidence and lets the model audit it. Accuracy is complemented by trajectory metrics: whether models actually use the sandbox, how often they verify, and where hosted and local models diverge.

## Results
Performance ranked differently across modes for the same models — no single "best model"; the harness mode interacts with model family. Mode-level differences are large enough that a harness decision (sandbox vs analytical tools) can dominate model selection. The authors explicitly recommend evaluating harness allocation when building and benchmarking agentic SE systems.

## Relevance to Our Domain
Direct input to our harness-design notes (ASSAY, Endless-Harness, harness-design-for-coding-agents): for AIOps/troubleshooting agents, don't ask "which model is best at RCA?" — ask "how much statistics should live in the harness?" The BARO-tools pattern (expose intermediate evidence, withhold the verdict) is a reusable design for keeping agents in the audit loop without letting them reinvent — or bypass — proven algorithms.

## References
- Paper: https://arxiv.org/abs/2612.24182
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.24182

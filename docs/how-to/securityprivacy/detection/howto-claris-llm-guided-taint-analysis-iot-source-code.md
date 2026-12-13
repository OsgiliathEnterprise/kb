---
title: 'When Firmware Analysis Gets Taint Wrong: LLM-Guided Taint Analysis of IoT
  Source Code'
diataxis: How-to Guide
domain: security-privacy
topic: detection
source: 'arXiv: When Firmware Analysis Gets Taint Wrong: LLM-Guided Taint Analysis
  of IoT (arXiv:2612.14384)'
source_url: https://arxiv.org/abs/2612.14384
date: 2026-12-10
keywords:
- knowledge-base
- detection
- security-privacy
- how-to
---
# How to Run LLM-Guided Source-Level Taint Analysis on IoT Firmware (Claris)

## Overview
**Claris** is an agentic framework that moves IoT vulnerability detection *left* — from firmware binaries into the vendors' **source code**, during development. Binary taint tools struggle with the semantic gap (recovering externally reachable sources, reasoning source→sink flows), producing both misses and false positives. Claris uses LLMs to resolve hard-to-model semantics (complex data structures, boundary constraints, project-specific sanitizers) into **checkable constraints**, then validates findings with two purpose-built mechanisms.

## When to Use
When you have source (or source-like) code for IoT firmware and need high-recall source identification plus low-false-positive taint paths — the regime where Semgrep/CodeQL rules under-approximate sanitization logic and binary tools (SaTC, FirmAgent) over-approximate reachability.

## Procedure
1. **Model the hard semantics with an LLM.** Have the LLM resolve complex data structures, boundary-related constraints, and project-specific sanitization functions, and convert each into a machine-checkable constraint. This is the step traditional taint engines cannot do.
2. **Identify candidate sources** reachable from externally exposed network services.
3. **Backward constraint analysis (precision filter #1).** Work backward from each candidate source to verify it is *actually externally reachable*, pruning sources no external input can hit.
4. **LLM-agent symbolic verification (precision filter #2).** For each candidate source→sink taint path, an LLM-agent-based symbolic verification engine checks path feasibility, killing infeasible flows while preserving recall.
5. **Validate findings manually before disclosure**, then benchmark against tools (Semgrep, CodeQL, SaTC, FirmAgent, OctopusTaint) and frontier LLM baselines (Claude-Opus-4.7, Codex-5.5).

## Results (from the paper)
- Evaluated on **36 real-world firmware codebases** (5 vendors, 6 device types).
- **707/762 ground-truth sources recovered — 92.8 % recall, 92.9 % precision**; best traditional baseline: 349 sources at 35.3 % precision → **+53.0 % F1**.
- **167 confirmed real vulnerabilities at 90.3 % precision** (FirmAgent: 47; OctopusTaint: 28; Claude-Opus-4.7: 16; Codex-5.5: 19).
- **132 previously unknown vulnerabilities found, 38 assigned CVEs.**

## Verification
The two-stage design is the load-bearing part: LLM-generated constraints and feasibility verdicts must be backed by the backward reachability check and symbolic verification — a bare LLM baseline (Claude-Opus-4.7 at 16 confirmed vulns vs Claris' 167) shows what skipping them costs.

## References
- Paper: https://arxiv.org/abs/2612.14384 (v1, 9 Dec 2026; cs.CR)
- Authors: Zhenhao Tian, Jingwei Feng, Jianwei Zhuge, Hetian Shi, Jingqin Lin, Shuai Wang, Yi He
- Related: [[reference-snyk-ai-sec-report-devsecops-implications]] (AI-assisted detection landscape), [[explanation-deccan-malicious-npm-llm-registry]]

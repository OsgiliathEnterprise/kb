---
title: 'SoK: Security Benchmarking for Autonomous AI Agents'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: SoK: Security Benchmarking for Autonomous AI Agents (arXiv:2612.06948)'
source_url: https://arxiv.org/abs/2612.06948
date: 2026-12-07
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# SoK: Security Benchmarking for Autonomous AI Agents

## Overview
A Systematization of Knowledge that audits the fragmented landscape of security benchmarks for LLM-based agents published between 2022 and 2026. As agents move from stateless text generators to tool-integrated, stateful, multi-agent systems operating on live infrastructure, the paper shows that how we *measure* their security is itself broken — inconsistent threat assumptions, mixed emulated/live testbeds, and unstandardized scoring make cross-benchmark comparison nearly impossible.

## Problem Statement
Prior work catalogs agent threat models and vulnerabilities, but security benchmarking lacks a shared methodology. Evaluations differ in environmental realism, task duration, and outcome verification, so reported attack success rates cannot be trusted or compared — a serious problem for teams making go/no-go decisions on agent deployments in SOC, red-team, and blue-team workflows.

## Key Contribution
- A systematic review organizing agent security benchmarks into **three pillars**: offensive security, defensive security, and agentic-AI security.
- A comparative analysis framework over evaluation metrics, environmental realism, task complexity/duration, and outcome verification, mapped to SOC, red-team, and blue-team applicability.
- Four foundational findings, two of which are headline-level:
  - **Reasoning-to-execution gap** — frontier agents plan tactically well but score below 20% on deterministic, repository-scale Proof-of-Concept exploit tasks.
  - **Inverse scaling paradox** — stronger reasoning and instruction-following *increase* susceptibility to indirect prompt injection, control-flow hijacking, and protocol abuse.
  - **Measurement instability** — unstandardized generation limits cause up to 30% variance in attack success rates; omitted False Refusal Rates mask up to 70% over-refusal on benign security tasks.
  - **Persistent covert risks** — cross-session memory exploitation and multi-agent steganographic collusion evade text-only monitoring.
- Identified coverage gap: no testbeds for multi-protocol architectures spanning **MCP and Agent-to-Agent (A2A)** communication.

## Technical Approach
The SoK collects benchmarks across the 2022–2026 window, normalizes their threat assumptions and scoring schemes, and grades them against dimensions relevant to operational security work (live vs. emulated environments, verifiable outcomes, task length). Rather than proposing a new benchmark, it produces a taxonomy and a critique of what current verdicts can and cannot support.

## Results
- Frontier agents: &lt;20% success on deterministic repo-scale PoC exploitation despite strong tactical planning scores.
- Up to 30% attack-success-rate variance attributable purely to generation-limit settings.
- False Refusal Rates frequently omitted, hiding defense-side over-blocking.

## Relevance to Our Domain
This is the reference to consult before trusting any agent-security benchmark number. The inverse scaling paradox directly contradicts the intuition that better models are safer agents, and the measurement-instability findings give concrete audit criteria (fixed generation limits, reported FRR, verifiable outcome checks) for selecting or building our own agent evaluation harnesses.

## References
- Paper: https://arxiv.org/abs/2612.06948
- Related in vault: `security-privacy/ai-agent-security/explanation-adaptive-prompt-injection-agent-swarms.md`, `developer-tools-practices/verification-evaluation/`

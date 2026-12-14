---
title: ITDRBench — Benchmarking AI Agents on Identity Threat Detection and Response
diataxis: Explanation
domain: identity-security
topic: authentication
source: arXiv
source_url: https://arxiv.org/abs/2612.18871
date: 2026-12-14
keywords:
- knowledge-base
- authentication
- identity-security
- explanations
---
# ITDRBench: Agent Identity-Threat Detection — Benchmark Specification

## Overview

ITDRBench is the first benchmark that evaluates whether LLM-based security agents can operate an **Identity Threat Detection and Response (ITDR)** workflow end to end: read signals, triage, and decide whether to escalate. Built with industry threat-hunting expertise (Okta threat-professionals curated every scenario), it shifts ITDR evaluation from "does the agent name the threat?" to "does the agent know *when to act*?".

## Problem Statement

Identity-centric attacks (session theft, token replay, credential stuffing, anomalous OAuth grants) dominate modern breach chains, and SOC teams are increasingly delegating triage to agents. Existing agent security benchmarks test knowledge or prompt-injection robustness, not operational judgment under realistic signal noise — precisely the competency that decides whether an agent can sit in an identity-security pipeline.

## Benchmark Specification

| Dimension | Value |
|-----------|-------|
| Scenarios | **247** realistic identity threat scenarios |
| Coverage | **10** identity attack tactics |
| Identity surfaces | **5** (sessions/tokens, credentials, OAuth/API, admin surfaces, directory) |
| Curation sources | Okta threat-professional hunting expertise, MITRE ATT&CK, STRIDE, cyber-range exercises |
| Agent inputs | Security logs + identity graph |
| Target output | Threat classification **plus** escalation decision |
| Action space | Respond (investigate/mitigate), escalate to analysts, or correctly stand down |

## Key Findings

- **Recognition ≠ action**: agents identify the threat type but systematically miscalibrate the response decision.
- Behavioral profile: risky events trigger escalation in **45–90%** of runs (model-dependent); benign events are over-escalated far less (&lt;10%), yet the combined reliability stays below production grade.
- **Model variance is large**: o4-mini was the strongest performer overall; Gemini 3 Pro the weakest — model choice changes the operational conclusion.
- Recommended architecture: **hybrid** — behavioral guardrails on the agent plus an external policy engine and human approval gates, rather than trusting unassisted agents.

## Relevance to Our Domain

This is the reference point for any agentic SOC/SecOps design touching identity: it provides a ready-made scenario suite, a calibration-first evaluation lens (false-positive cost of escalation matters as much as detection), and evidence that policy engines must remain outside the model. Use the tactic/surface matrix when designing your own identity-agent eval sets.

## References

- Paper: https://arxiv.org/abs/2612.18871
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.18871

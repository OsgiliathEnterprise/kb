---
title: 'SAFE-IR: Evidence-Constrained Authorization for Agentic Incident Recovery'
diataxis: How-to Guide
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: SAFE-IR: Evidence-Constrained Authorization for Agentic Incident Recovery
  (arXiv:2612.05996)'
source_url: https://arxiv.org/abs/2612.05996
date: 2026-12-04
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- how-to
---
# SAFE-IR: Evidence-Constrained Authorization for Agentic Incident Recovery

## Overview

SAFE-IR is an open-source Java/Spring Boot prototype implementing a concrete pattern for agentic incident response: **separate remediation proposals from authorization**. A language-model agent may *propose* operational fixes, but a deterministic gate — Evidence-Constrained Remediation Authorization (ECRA) — decides whether each proposal executes, is denied, or is held for human approval.

## Problem Statement

Language-model agents can propose plausible operational fixes, but a plausible proposal is not authorization to change a production service. The failure mode this targets: an agent's confident output being treated as an execution decision.

## How It Works (the pattern)

1. **Proposer**: a rule-based or locally hosted Ollama model suggests a remediation action for the observed incident.
2. **Deterministic gate (ECRA)**: evaluates each proposal against three evidence dimensions — telemetry completeness, corroborating symptoms, and action risk — and returns one of three verdicts: allow, deny, or hold-for-human-approval.
3. **Human-in-the-loop**: held proposals wait for explicit approval; the gate itself never invokes the model.

The key property is that authorization logic is deterministic code, not a second LLM call — the model stays on the proposal side of the boundary.

## Results and Honest Limits

- **Six fixed synthetic incidents**: the gate removed both unsafe executions observed without it, but recoveries fell from five to two — because held approvals were never granted and denied proposals were never revised. Recovery in this setup is assigned by an oracle, not observed on running workloads, so the numbers illustrate the safety/availability tradeoff rather than measure efficacy.
- **Preliminary live fault-injection evaluation**: locally hosted model, replayed proposals, external HTTP health probes on containerized services. Both ungated and ECRA-gated configurations restored service in 3 of 5 scenarios; ECRA additionally denied uncorroborated restart proposals in the two latency scenarios.
- The paper explicitly reports its confounders and includes a protocol for a fuller evaluation — rare and valuable honesty for this genre.

## Relevance to Our Domain

A reusable reference implementation (github.com/deepakjain0812/safe-ir) for the proposal/authorization split that appears across the KB's agent-governance notes: proposer models generate, deterministic policy decides. The synthetic results quantify the real cost of strict gating — availability drops when there is no approval workflow or proposal-revision loop behind the gate — so deploying ECRA-style gates requires building the human-approval path first.

## References

- Paper: https://arxiv.org/abs/2612.05996
- Implementation: https://github.com/deepakjain0812/safe-ir
- Preprint: https://doi.org/10.5281/zenodo.24372409

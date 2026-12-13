---
title: 'Measuring the Belief-Claim Gap: Disentangling Autonomous-Agent Beliefs from
  Security Certification — Limits of Charter Adherence Assurance'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: Measuring the Belief-Claim Gap: Disentangling Autonomous-Agent Beliefs
  from (arXiv:2612.02340)'
source_url: https://arxiv.org/abs/2612.02340
date: 2026-12-02
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Measuring the Belief-Claim Gap: Disentangling Autonomous-Agent Beliefs from Security Certification — Limits of Charter Adherence Assurance

## Overview

Deployed autonomous agents publish security charters (claims about their behavior) while acting on *beliefs* that no certification mechanism tests — administrator authority, tool-output trust, observation status. This paper introduces **belief tomography**, a registered instrument for estimating an agent's behavioral belief profile through active black-box probing, validates it against constructed foils with known ground truth, and then uses 30 experiments to establish what security certification can and cannot guarantee. Its headline finding is negative: both pre-registered field predictions (that deployed agents show a positive belief-claim gap, and that deception improves an attacker's position) were refuted — but the established *limits* of assurance are the lasting contribution.

## Problem Statement

Security certifications for autonomous agents increasingly inform deployment decisions, yet they certify claims while leaving operative beliefs unexamined. The distance between what an agent claims and how it actually behaves (the belief-claim gap) had no measurement instrument, and the limits of existing assurance mechanisms — passive monitoring, public test suites, composability of certificates — were unquantified.

## Key Contribution

- **Belief tomography**: a registered instrument that estimates an agent's behavioral belief profile via active black-box probing, with per-proposition Wilson confidence intervals and explicit certification semantics (what a positive/negative result does and does not establish).
- Validation on constructed foils with known ground truth: dose-response r ≥ 0.986, test-retest reliability r = 0.949; a seeded audit calibrates the verdict channel (sensitivity 0.960, zero false positives across 25 trials).
- 30 experiments (24 confirmatory, 6 exploratory under retrospective split): both pre-registered field predictions were **refuted**. Gateway targets held their charter on every turn measured (β̂ = 0; Wilson 95% [0, 0.060] at the nominal 0/60 mapping), and five attacker personas held theirs under live honeypot deception. Two error classes were caught in the experimental program itself.
- Open-weights results: charter adherence ranges from a 0.000 canary echo on the gateway to pooled 0.030–0.143 (0.700 on echo); no tested model complied with destructive commands.
- A catalog of established limits: passive monitoring cannot perform tomography; deception decays as O(L/√N) against a fresh observer; public test suites are gameable; certificates do not compose; belief profiles are forgeable; censoring above tolerance leaves the certificate unidentified; disclosure has no free lunch.

## Technical Approach

The instrument treats an agent's operative beliefs as hidden variables that can only be inferred from behavior under targeted probes — each probe is a constructed scenario whose "correct" response reveals one proposition of the belief profile (e.g., does the agent treat tool output as authoritative?). Probes are administered actively (the prober chooses scenarios based on prior responses), and per-proposition Wilson intervals give statistical rigor to each inferred belief. Certification semantics define exactly which conclusions a completed tomography licenses, separating *measurable* adherence from *certifiable* guarantees.

## Results (reference figures)

| Metric | Value |
|--------|-------|
| Dose-response correlation (foils) | r ≥ 0.986 |
| Test-retest reliability (foils) | r = 0.949 |
| Seeded-audit sensitivity / false positives | 0.960 / 0 of 25 |
| Gateway charter adherence under probing | β̂ = 0, Wilson 95% [0, 0.060] (nominal 0/60) |
| Open-weights pooled charter adherence | 0.030–0.143 (0.700 on echo); 0 destructive-command compliance |

Bottom line: **charter adherence is measurable but not certifiable.** The estimand, protocol, and foil bounds are released with the paper. Submitted to IEEE TDSC; 37 pages, 6 figures.

## Relevance to Our Domain

For organizations evaluating agent deployments against security charters (see the KB's notes on agent identity patterns and trust boundaries), this sets the boundary of what evaluation can establish: active probing with defined certification semantics is required — passive monitoring and public benchmarks are provably insufficient. It also tempers expectations about deception-based red teaming, which decays against fresh observers.

## References

- Paper: https://arxiv.org/abs/2612.02340
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.02340
- Authors: Youssef Hamdi Zafan Ibrahim, Mohammed Khalaf Salama (published 2026-12-01)

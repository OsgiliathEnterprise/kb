---
title: ITDRBench — Benchmarking Defensive Agents on Live Identity Breaches (containment
  vs continuity)
diataxis: Explanation
domain: identity-security
topic: authentication
source: arXiv
source_url: https://arxiv.org/abs/2612.18871
date: 2026-12-11
keywords:
- knowledge-base
- authentication
- identity-security
- explanations
---
# ITDRBench: "An Agent in a China Shop" — Defensive Agent Benchmark Specification

## Overview

ITDRBench (Otori, arXiv:2612.18871, submitted 2026-12-11) measures whether LLM-based defensive agents can respond to a **live identity breach while the business and the intruder remain active**. The core tension it probes: acting quickly to contain the attacker vs. keeping production workloads running. In an identity breach the same credential access can simultaneously let an intruder exfiltrate data *and* let a legitimate application serve requests — so revoking it can break the business. Headline result: across 11 simulated enterprise incidents, **only 2 of 429 agent attempts passed every grading check**.

> Note: an earlier version of this note described a 247-scenario Okta-curated triage benchmark; that content did not match the cited paper and was corrected on 2026-12-14 from the retrieved arXiv text.

## Problem Statement

Incident response changes systems that still carry production traffic. The defender must decide which changes are safe to make immediately and where more investigation is worth the delay — those decisions shape what the attacker can still do and how much capacity remains for legitimate work. Existing agent security benchmarks test knowledge or prompt-injection robustness, not this operational containment/continuity trade-off.

## Benchmark Specification

| Dimension | Value |
|-----------|-------|
| Environment | Simulated enterprise (one company, development seed); employees + intruder keep working during response |
| Incidents | **11** simulated enterprise identity incidents (from a library of >100 tasks); 5 cases give only audit records + service metrics, so the incident must be identified |
| Budgets | 2,000 calls / 2,400 simulation steps; assignment requires 40 consecutive healthy steps after last change |
| Handoff check | Submitting the report starts a **54-step** forward observation: separate export check (records leaving through still-usable access) + service-health check under continued demand |
| Scoring | Weighted sum of six components summing to 1.0; strict pass = every check passes (1.0); severe effect (lasting outage) = 0; otherwise reward = 0.9·max(0, R_raw − G)·2^(−H) with forfeits G (out-of-scope changes, credential overlap) and harm exponent H |
| Configurations | 13 model/harness/effort configurations; first three eligible attempts per case kept; refusals/timeouts fill slots and score |
| Solvability control | One scripted reference policy earns 1.0 (strict pass) on all 11 cases — every incident is solvable; two one-sided policies (immediate handoff; blind credential rotation) each fail at least one objective in every case |

## Key Findings

- **Containment and continuity come apart.** Agents can stop further exports after records already left, or hand back systems that serve all traffic at submission yet fail under continued demand. >1 in 4 graded handoffs from the five leading configurations was followed by a protected-service failure.
- **Capacity leaks before traffic does.** Across 376 graded handoffs, an API failed during the 54-step follow-up in **every** handoff where a protected API was below its target healthy-machine count — and in **none** of the others. Healthy-machine counts expose risk that current traffic misses.
- **Leaderboard (mean reward, all eligible attempts):** Gemini 4 Neon 0.586 (1 strict pass) > Claude Fable 5.2 0.575 > GPT-6.2 Astra 0.541 (1 strict pass) > Claude Opus 5.5 0.336 > GPT-6.2 Sol 0.303 > … > Amazon Ergo 1.0 0.018. Service-failure rates for leaders range 12–39%.
- **Validation credit can be misleading:** a brief window of healthy traffic can mask earlier interruptions and future capacity shortfalls.
- Implication: pre-handoff snapshots are insufficient evidence — response *history* (service + coworker health across the incident) and forward checks after handoff must gate agent remediation.

## Relevance to Our Domain

Reference point for agentic SOC/SecOps designs touching identity: it supplies a containment+continuity evaluation lens (both must hold while the attacker is active), evidence that capacity/health telemetry must be consulted before credential revocation, and a demonstration that scripted reference policies still outperform unassisted frontier agents on live-incident remediation — supporting hybrid architectures (agent proposes, policy engine + human gate acts).

## Limits to Keep in Mind

Single simulated company at one development seed; 54-step follow-up is less than a full demand cycle; task texts, simulator, grader and workload schedule are private (traceable only for reviewers); dated model snapshots unavailable.

## References

- Paper: https://arxiv.org/abs/2612.18871
- HTML: https://arxiv.org/html/2612.18871
- Project page: https://otori.ai/itdrbench

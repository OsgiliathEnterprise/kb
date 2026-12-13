---
title: 'SALT: Fail-Fast Session Admission for Prefix-Cached LLM Serving under Overload'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: SALT: Fail-Fast Session Admission for Prefix-Cached LLM Serving under
  Overload (arXiv:2612.11196)'
source_url: https://arxiv.org/abs/2612.11196
date: 2026-12-08
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# SALT: Fail-Fast Session Admission for Prefix-Cached LLM Serving under Overload

## Overview
SALT (Session Admission via Life Tables; Dai et al., 13 pp.) tackles a specific failure mode of modern LLM serving: **metastable collapse of prefix-cached vLLM nodes under transient overload**. The insight is architectural — prefix caching makes long agentic sessions cheap, but it forces a node's GPU memory to simultaneously hold **running requests and the cache that accelerates them**, coupling the two into a positive-feedback trap.

## Problem Statement
A short overload can collapse vLLM, leaving **cache hits and goodput at zero long after the load subsides** — classic metastability. Capping active sessions prevents the collapse, but existing session-level controllers **park** (queue) the sessions they cannot admit. The authors show via a queueing model that parking converts a transient overload into a **lasting backlog**, whereas **rejecting excess sessions at their first request** confines the after-effect to sessions already admitted.

## Technical Approach
SALT is session-level admission control for **unmodified vLLM**:
- **Decide once per session, at its first request**; never reject a turn of an already-admitted session (no mid-session starvation, preserving prefix-cache value of admitted sessions).
- **Self-sizing session window, no tuning**: each session is budgeted at its **lifetime-average KV-cache footprint**, learned online in a **"life table"**, plus a **Gaussian margin** for headroom.
- Fail-fast rejection at admission is the overload control; the life table continuously calibrates how many sessions fit alongside the prefix cache.

## Results
- In **23 overload runs, SALT never collapsed**; vLLM's default scheduler collapsed in **22 of 23**.
- Post-overload goodput: **6.7×** over vLLM default scheduler, **+33%** over Mooncake-style request rejection.
- Versus parking-based controllers (CONCUR, Basin): starts **2.5–3.4× as many sessions** within the first-token latency objective.

## Relevance to Our Domain
- Directly applicable to our agentic-serving capacity notes: with agent workloads (long multi-turn sessions + prefix caching), **request-level rejection policies (Mooncake-style) and session parking are both provably worse than first-request session admission** — a policy to adopt in front of vLLM gateways before reaching for scheduler forks.
- The "life table" is a neat pattern: an online per-class lifetime-average resource estimator replacing hand-tuned admission thresholds — transferable to any admission problem where per-tenant footprint is unknown a priori.
- Metastability framing reinforces the vault's incident-response angle: the symptom to look for in dashboards is *cache hits and goodput pinned at zero after load normalizes*.

## References
- Paper: https://arxiv.org/abs/2612.11196 (cs.DC, cs.LG, cs.PF)
- Related in vault: `explanation-velserve-tail-calibrated-scheduling.md`, `reference-stint-productive-preemption-long-output.md`, `explanation-contexture-runtime-context-eviction-agent-serving.md`

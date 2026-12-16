---
title: RouteLeak — Contention Leakage Behind Cache-Aware LLM Routers
diataxis: Explanation
domain: security-privacy
topic: llm-privacy
source: 'arXiv: RouteLeak — Contention Leakage Behind Cache-Aware LLM Routers (arXiv:2612.23842)'
source_url: https://arxiv.org/abs/2612.23842
date: 2026-12-16
keywords:
- knowledge-base
- llm-privacy
- security-privacy
- explanations
---
# RouteLeak — Contention Leakage Behind Cache-Aware LLM Routers

## Overview
Production LLM gateways route requests to the replica that already holds a matching prompt prefix, because cache hits skip prefill. RouteLeak shows this placement decision is itself a tenant-isolation failure: even when per-tenant cache *salting* removes the classic cache-hit timing channel, an attacker can still infer another tenant's activity from contention on shared replicas. The framework decomposes the leakage surface into salt forwarding, replica placement, and timing, and tests each independently across five open-source routers.

## Problem Statement
Cache side channels in multi-tenant serving are usually modeled as "can a hit be detected?" The standard mitigation is a per-tenant cache salt, which closes the hit-detection channel by disabling cross-tenant reuse. But a router that steers on text similarity still *co-locates* semantically similar tenants, and co-located requests contend for the same GPU's memory bandwidth and scheduler — a second, salt-independent channel that had not been systematically tested.

## Key Contribution
- **RouteLeak framework**: three separate probes for (1) whether salts are actually forwarded to the engine cache, (2) whether placement correlates tenant activity, and (3) whether timing reflects contention.
- **Empirical result on five open-source routers**: cache salting reduced cache-hit identification to near chance, but contention *still* revealed victim activity behind three routers that matched on plain text.
- **Namespace-aware routing key as fix**: in a controlled comparison it dropped victim-prefix identification from 100 % to 12 % (vs 10 % guessing).
- **Implementation bugs found**: routers silently dropping chat-template salts and omitting fields from routing keys — i.e., the intended isolation was not even active in some deployments.

## Technical Approach
The framework separates the three stages of the routing pipeline so each can be attacked independently: does the salt reach the KV cache, does the placement function leak which replica the victim got, and does queueing delay on that replica leak the victim's presence. Attackers observe their own latency while a victim's traffic varies; routers whose routing key is derived from raw text place similar tenants together, making contention predictable and informative.

## Results
- Salting alone: near-chance cache-hit identification (good) but three routers still leaked victim activity via contention (bad).
- Namespace-scoped routing keys: identification collapses from 100 % to 12 %.
- Bugs: dropped chat salts, missing routing-key fields in real open-source routers.

## Relevance to Our Domain
This pairs with the KV-cache serving notes (KVCompass, PrefixBench, Isonomy-line work): prefix-aware routing is an optimization *and* an isolation boundary. Practical guidance for anyone operating an LLM gateway: verify salts are forwarded end-to-end, and treat the routing key as security-critical — it must be namespace-scoped, not raw-text-derived.

## References
- Paper: https://arxiv.org/abs/2612.23842
- Related: Governing the KV Cache (timing side channels) https://arxiv.org/abs/2608.09225 ; Isonomy request-level isolation https://arxiv.org/abs/2611.27596
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.23842

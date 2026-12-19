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

## Ecosystem Context (added 2026-12-16)
RouteLeak lands in a fast-moving cluster of 2026 work showing the KV-cache timing channel is *not* closed by salting alone:

- **"Where the Savings Go" (arXiv:2611.20291)** — the sharpest corroboration of RouteLeak's contention thesis: even "hide the hit" defenses leak because a step-based scheduler passes the saved prefill time to *every* request queued behind the hit. One probe, bracketed by the attacker's own one-token listener bursts, detects a cached 256-token text with advantage ≥ 0.98 on a single vLLM instance under production-trace replay. Hiding hits on vLLM/SGLang falls to one probe; random delays must be ~10× the shift to matter. They prove a rate-limited tenant's gain from content written by k other accounts is O(k × allowed leakage) — at zero leakage only the provider keeps the savings. Notably, cache-blind routing (round-robin) does dilute the attack by 1/N, but it dilutes honest reuse by the same factor — the same "isolation vs. reuse" trade RouteLeak's namespace-key fix fights.
- **KVGov (arXiv:2608.09225, already cited)** — the defense side of the same debate: HMAC-keyed per-principal salts (`σ_p = HMAC_K(secret, principal_id)`) are the necessary-and-sufficient component against PROMPTPEEK/EarlyBird/InputSnatch, and *boundary salting* (salt injected at the divergence block, not the chain root) retains ~93 % of prefix-cache benefit. This is the concrete design behind RouteLeak's "namespace-aware routing key" prescription.
- **CacheProbe (arXiv:2605.30613)** — a real-world instance of RouteLeak's "salts silently not forwarded" bug class: OpenRouter's shared-organizational-credential model bypassed provider-level cache isolation (100 % cross-account hit rate via Groq metadata, p = 4×10⁻¹⁵ timing evidence via Fireworks), while direct API and BYOK modes stayed properly isolated. The failure sat in the *gateway*, exactly where RouteLeak found dropped chat-template salts and missing routing-key fields.
- **Reliability caveat (arXiv:2609.06853)** — contention itself degrades attack reliability: Cohen's d of the hit/miss signal drops from ~0.78 (quiet) to ~0.21 under two synthetic workers, so measurements on idle systems overstate real attack reliability. Attackers (and defenders benchmarking with RouteLeak-style probes) should test under production-like load.

**Practitioner consensus crystallizing around gateway rules** (Awide Labs, Eupraxia/LMCache, AI Router, Metrum router docs): (1) the gateway — never the client — sets `cache_salt` from the authenticated identity, and client-supplied `cache_salt`/`kv_transfer_params`/multimodal `uuid` fields are dropped; (2) salts are HMAC-derived from a ≥32-byte server secret (a tenant-name salt is guessable and reopens the channel); (3) salt scope = trust boundary (per-tenant for SaaS, per-user for HR/medical/legal data); (4) close non-API surfaces — `/metrics`, `/load`, and the KV-events stream leak hit counts and salts in the clear; (5) vLLM must not be reachable around the front end; (6) validate isolation with a red/blue-tenant latency experiment, not a cache-hit-rate chart; and beware connector details — vLLM's in-process LMCache connector does not carry the salt (use the multiprocess connector).

## References
- Paper: https://arxiv.org/abs/2612.23842
- Related: Governing the KV Cache (timing side channels) https://arxiv.org/abs/2608.09225 ; Isonomy request-level isolation https://arxiv.org/abs/2611.27596
- Limits of hiding cross-tenant cache hits: https://arxiv.org/abs/2611.20291
- CacheProbe (OpenRouter gateway cache isolation audit): https://arxiv.org/abs/2605.30613
- Contention-induced reliability collapse: https://arxiv.org/abs/2609.06853
- Gateway salt practice: https://www.awide.io/blog/kv-cache-isolation ; https://readthedocs.eupraxia.io/docs/llm-inference/kv-cache-multi-tenant/ ; https://airouter.kz/en/blog/prefix-cache-isolation-for-every-tenant
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.23842

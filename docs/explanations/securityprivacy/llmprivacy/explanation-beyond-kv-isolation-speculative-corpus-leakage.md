---
title: Beyond KV Isolation — Cross-Tenant Leakage from Shared Speculative Decoding
  Corpora
diataxis: Explanation
domain: security-privacy
topic: llm-privacy
source: 'arXiv: Beyond KV Isolation: Cross-Tenant Leakage from Shared Speculative
  Corpora in LLM Serving (arXiv:2612.26615)'
source_url: https://arxiv.org/abs/2612.26615
date: 2026-12-17
keywords:
- knowledge-base
- llm-privacy
- security-privacy
- explanations
---
# Beyond KV Isolation — Speculative Decoding as a Cross-Tenant Leakage Channel

## Overview
Lyu, Chen and Chen show that tenant isolation in LLM serving has a blind spot beyond the KV cache: **history-based speculative decoding**. Drafters like SGLang's NGRAM and vLLM's suffix-decoding variants continuously ingest token sequences from *live requests* into a shared corpus and retrieve matching continuations to draft tokens. Because corpus updates and retrievals are not tenant-isolated, one tenant's private history measurably changes another tenant's decoding behaviour — and, unlike timing channels, this one is *directly observable* through speculative acceptance counters that the serving API returns in the attacker's own responses.

## Problem Statement
Production serving stacks increasingly treat KV-cache isolation as "tenant isolation done." Speculative decoding's draft corpus is a second, unguarded shared state: it is written by all tenants and read by all tenants. The research question: does influence from victim traffic into the shared corpus constitute a viable, stable exfiltration channel even when KV isolation, per-tenant namespaces, and prompt-cache partitioning are all correctly enforced?

## Key Contribution
- Identification of a **new side-channel class in LLM serving**: shared speculative-decoding corpora (NGRAM/suffix drafts) as cross-tenant leakage surfaces, orthogonal to KV-cache and prefix-cache channels.
- A **statistical distinguishing oracle** built from acceptance counters: an attacker observes their own speculative acceptance statistics to infer which continuations other tenants inserted into the corpus.
- Strong empirical results in SGLang: with a single victim request, no admin resets, and no victim replay, the attacker identifies the victim's secret from known candidates in **30/30 consecutive trials**.
- A candidate-free campaign: exact reconstruction of **7/18 synthetic secrets (38.9%)**, average longest-common-substring coverage **84.6%**.
- Cross-engine confirmation: shared-corpus influence also observed in a vLLM suffix-decoding variant.

## Technical Approach
The attack is an inference game over the draft corpus. The attacker sends their own requests whose prefixes collide with regions of the shared ngram/suffix corpus. When a victim's private sequence has been ingested, the attacker's draft acceptance statistics shift in a detectable way (more/fewer speculative tokens accepted at specific continuations). Repeated observations of acceptance counters — a first-class, already-exposed telemetry field — yield a distinguishing test between hypotheses about victim content, without any latency measurement.

## Results
- Candidate-list identification: 30/30 trials with one victim request (SGLang NGRAM).
- Free-form reconstruction: 38.9% exact recovery, 84.6% mean LCS coverage (18 secrets).
- Confirmed on two serving engines (SGLang NGRAM, vLLM suffix variant).

## Relevance to Our Domain
This joins our cache-side-channel family ([[explanation-routeleak-contention-leakage-cache-aware-routers]], [[reference-kvcompass-prefix-cache-discovery]]) and forces a revision of multi-tenant serving threat models: **isolation audits must enumerate every shared mutable structure in the engine** — KV cache, prefix cache, router state, *and now draft corpora*. Operationally: disable cross-request speculative data structures (or partition them per tenant) in multi-tenant deployments, and scrutinize whether acceptance counters/speculative telemetry need to be exposed to callers at all. Note the channel survives even when the victim is never replayed — a materially lower attack cost than classic timing channels.

## References
- Paper: https://arxiv.org/abs/2612.26615
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.26615
- Related: explanation-routeleak-contention-leakage-cache-aware-routers, explanation-bolt-kv-confidential-llm-serving, explanation-cokv-kv-page-ownership-multi-agent-serving

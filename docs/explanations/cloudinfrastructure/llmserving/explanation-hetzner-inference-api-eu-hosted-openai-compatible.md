---
title: 'Hetzner Inference API: EU-Hosted OpenAI-Compatible LLM Serving with Zero Data
  Retention'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: HackerNews
source_url: https://www.hetzner.com/ai/inference-api/
date: 2026-12-01
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Hetzner Inference API: EU-Hosted OpenAI-Compatible LLM Serving with Zero Data Retention

Hetzner (the German cloud/GPU provider) now offers a hosted **AI inference API** for open-weight models. It is notable less for the models than for the combination of properties it packages: **OpenAI- and Anthropic-compatible endpoints, zero data retention by default, EU-only hosting, per-token pricing with prompt-cache discounts, and no subscription**. This note explains what the service actually offers technically and where it fits in the LLM-serving landscape.

## Core Technical Properties

### Dual API compatibility
The interface is compatible with **both** the OpenAI and Anthropic API formats. Projects using either client SDK can point at Hetzner without rewriting request/response handling — the same reason OpenAI-compatible APIs have become the de-facto interchange format for self-hosted and third-party inference (vLLM, LiteLLM, etc.).

### Zero data retention
- Chat histories and generated output are **not stored** and **not used for training**. This is a policy applied to all customers — nothing to configure.
- Prompt caching requires briefly holding parts of prompts in RAM; those fragments are not retrievable and are discarded automatically by the servers.
- Log files and billing data contain no request content.

For GDPR-sensitive workloads this matters: data residency (Hetzner's own EU data centers, ISO 27001-certified) plus zero retention removes two of the main objections to sending prompts to a third-party API.

### Prompt caching economics
Recurring prompt prefixes are billed at a reduced **cached-input rate** (e.g. GLM 5.3 Flash: €0.10/M input tokens, €0.025/M cached — a 75% discount on repeated context). For agent workloads with long, stable system prompts or few-shot blocks, this is where most of the cost saving comes from.

### Rate limits and cost control
- Default: **100 requests per minute per model per API token** (concurrent requests count); higher limits can be set in the console.
- A per-token usage cap plus an account-level limit apply; within limits, continuous automated use is permitted.
- No subscription — pay per million tokens only.

## Models and Pricing (as of 11-2026)

| Model | Developer | Params | Context | Tasks | Input € /M tok | Cached input € /M tok | Output € /M tok |
|---|---|---|---|---|---|---|---|
| GLM 5.3 Flash | zai-org | 320B (MoE) | 1,048,576 | chat, code, vision | 0.10 | 0.025 | 0.40 |
| GLM 5.3 | zai-org | 753B | 1,048,576 | chat, code | 0.63 | 0.158 | 2.52 |
| Kolibri 1 | Aleph-Alpha | 78B | 262,144 | chat, code | 0.07 | 0.018 | 0.28 |
| BGE M3 | — | — | — | embedding | 0.01 | — (free) | free |

Notes: prices exclude VAT; embeddings (BGE M3) are effectively a cheap companion service for RAG pipelines hosted in the same EU region.

## Where It Fits

- **Against OpenAI/Anthropic APIs**: open weights (no lock-in to a closed model), EU residency, zero retention as default rather than an enterprise-tier feature — at the cost of not having frontier closed models.
- **Against self-hosting on Hetzner GPU servers**: no capacity management, near-zero cold-start friction (create a token in the console and call it); you trade control for convenience and pay per token instead of amortizing hardware.
- **Against other EU inference providers** (e.g. Mistral's La Plateforme, Aleph Alpha Cloud): Hetzner's angle is commodity open-weight serving with transparent per-token pricing and prompt-cache discounts, rather than a proprietary model lineup. Kolibri 1 (Aleph-Alpha) in the catalog bridges that gap somewhat.
- **For agent stacks**: dual OpenAI/Anthropic compatibility means existing agent frameworks (which typically target one of those SDKs) can be re-pointed at Hetzner by changing the base URL and API token — useful for keeping sensitive agent traffic inside the EU.

## Practical Considerations

1. **Model availability is narrow** — four models at launch; plan for model churn as open-weight releases move fast.
2. **Vision support is limited to GLM 5.3 Flash**; the larger GLM 5.3 and Kolibri are text-only.
3. **Prompt-cache discount design mirrors OpenAI's**: it rewards stable prompt prefixes, so structure agent prompts with static content first.
4. **Rate limits (100 req/min default)** are fine for most app workloads but may need raising for high-fanout agent loops; the console allows this.

## References

- [Hetzner Inference API (product page)](https://www.hetzner.com/ai/inference-api/)
- [Hetzner Inference API documentation](https://docs.hetzner.com/ai/inference-api/overview)
- Related KB note: [[howto-litellm-zero-api-key-cross-cloud-gateway-entra-jwt]] (routing across multiple inference providers behind one gateway)

---
title: 'Cadence: Regulating the Speculation Externality in LLM Serving'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Cadence: Regulating the Speculation Externality in LLM Serving (arXiv:2612.04294)'
source_url: https://arxiv.org/abs/2612.04294
date: 2026-12-03
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# Cadence: Regulating the Speculation Externality in LLM Serving

## Overview
Speculative decoding (SD) is a standard decode accelerator — a small draft model proposes several tokens and the target model verifies them in one pass. But when an entire batch shares each decode step, one request's long draft stretches the step for *everyone*, while only requests whose drafts actually get accepted benefit. Cadence (Gandhi & Kozyrakis, Stanford) names this shared cost the **speculation externality** and controls it with a per-step latency cap: every speculative step is allowed to run only as long as it can be repaid by at least one token for every request in the batch. Result on Qwen3-32B under high load: 1.30× throughput over plain autoregressive (AR) decoding and 1.26× over SGLang's default SD, while collapsing the share of regressing requests from 31.4% to 0.53%.

## Problem Statement
Serving engines tune SD for **mean** throughput, which hides a per-request cost: in a batched step, all requests wait through the same decode latency, but only requests with accepted draft tokens gain anything. Draft acceptance varies across requests and over time, so some requests *regress* — they finish slower than if the engine had run plain AR decoding for them. In one measured step of 112 requests, SGLang's default SD (SGL-SD) delivered +13% throughput overall while **26% of individual requests regressed**. The question Cadence answers: how do you keep SD's aggregate speedup without letting any request pay more than it gains?

## Key Contribution
- Formalization of the **speculation externality**: a step's latency beyond one AR step (which yields exactly one token per request).
- A **per-step delay cap** per request, bounded above by the step latency beyond one AR step — a value known *before* drafting, so it is enforceable without prediction.
- An **all-or-none floor**: whenever there is headroom for one extra token per request, every speculative step verifies each request's first draft token, guaranteeing no request loses to speculation.
- A utility-based fill policy that packs remaining step capacity with the draft tokens expected to add the most utility, using a single offline acceptance curve shared by all requests.

## Technical Approach
The mechanism reduces to choosing one allowed step latency per step — set by whichever request is closest to its delay cap. Within that limit: (1) the floor phase verifies each request's first draft token if headroom exists; (2) the fill phase adds further draft tokens ranked by expected utility, where "expected" comes from one offline-calibrated acceptance curve (identical for every request — no per-request modeling); (3) among candidate step sizes, the operator's utility function picks which to run. Because the cap is derived from a quantity known before drafting, the controller adds no speculative prediction overhead and stays fully online.

## Results
On Qwen3-32B under high load (average 33.8 requests/s):
- Throughput **1.30× AR decoding** and **1.26× SGL-SD**.
- Regression rate (share of requests slower than AR) drops from **SGL-SD's 31.4% to 0.53%** — essentially eliminating the tail of users who lose to speculation.

## Relevance to Our Domain
This is a drop-in pattern for any paged serving engine that enables SD behind a shared batch: if you ship speculative decoding, you should measure per-request regression (not just mean TTFT/TBT) and cap step length against the one-AR-step baseline. It pairs with our other tail-latency notes — VelServe (tail-calibrated prefill budgets) attacks decode jitter from the scheduling side; Cadence attacks it from the SD side. The "one offline acceptance curve for all requests" design is a good template for keeping per-step controllers cheap at serving scale. Related: [[explanation-velserve-tail-calibrated-scheduling]], [[how-to-specsearch-hardware-aware-speculative-decoding]].

## References
- Paper: https://arxiv.org/abs/2612.04294 (Gandhi, Kozyrakis)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.04294

---
title: 'Two Birds, One Pass: Unified Prefill and Decode Routing for PD-Disaggregated
  LLM Serving'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Two Birds, One Pass: Unified Prefill and Decode Routing for PD-Disaggregated
  (arXiv:2612.14893)'
source_url: https://arxiv.org/abs/2612.14893
date: 2026-12-14
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Two Birds, One Pass: Unified Prefill and Decode Routing for PD-Disaggregated LLM Serving

## Overview
Zhang, Zhao, Zhang & Wang challenge the standard assumption that prefill and decode routing in PD-disaggregated serving are fundamentally heterogeneous problems needing separate policies. Their insight: both phases' routing decisions can be **derived from the same prefill pass** — prefill is the only stage that computes over the full input context, so a carefully designed prefill-only pass can supply all the signals decode routing needs.

## Problem Statement
Disaggregated serving splits prefill and decode onto dedicated instances; routing quality governs TTFT and TBT. Existing designs treat prefill routing (KV-reuse vs load balance) and decode routing (unpredictable generation demand) as separate, independently tuned problems — duplicated machinery, misaligned objectives, no shared scheduling view.

## Key Contribution
- **Prism**, a unified routing framework built on a single prefill-only pass that yields both routing objectives.
- **Semantic-aware prefill router** — routes by prefix similarity *and* load using compact per-instance representations, jointly optimizing KV reuse and balance.
- **Length-aware decode router** — predicts generation length from the same prefill-pass signals and performs memory-aware request placement across heterogeneous decoder instances, mitigating decode congestion.

## Technical Approach
Instead of a decode-side predictor plus a separate cache-aware prefill balancer, Prism extracts semantic and length signals during the one unavoidable prefill computation and feeds both routers from that shared representation — "two birds, one pass." The decode router's generation-length estimate lets the scheduler account for *future* token load rather than current occupancy.

## Results
Evaluated with two LLMs, two workloads, and three routing baselines. Against prefix-aware baselines, Prism significantly reduces routing overhead while maintaining effective KV-cache reuse; under high-load serving it reduces **E2E P99 latency by up to 95.7%** versus existing routing approaches (arXiv abstract, verified 2026-12-10; 11 pages, 11 figures).

## Relevance to Our Domain
Sits directly in our PD-disaggregation thread (Callo, DistServe-style notes): the "derive decode signals from prefill" idea eliminates an entire class of decode-length predictors and unifies the scheduling plane — a design simplification worth tracking before it lands in vLLM/SGLang-style stacks. Cross-reference our Kairos/PrefillShare-style findings from SearXNG cross-check (prefill deflection, unified routing are an active 2026 cluster).

## Industry Context — where Prism's routers would land (web check, 2026-12-14)

Production P/D stacks already ship the two routing halves Prism unifies, but as separate machinery — exactly the duplication Prism targets:

- **llm-d** (Red Hat/Google-led vLLM router): prefill side uses a `prefix-cache-affinity-filter` gated by a calibrated `peakPrefillThroughput` plus a `token-load-scorer`; decode side uses an `active-request-scorer` that picks the fewest-in-flight pod — a *concurrency* proxy, not a length prediction. Prism's length-aware decode router would replace that proxy with a predicted token load.
- **vLLM**: official P/D guide (Sep 2026) frames the win as **goodput** (sustained rate meeting TTFT *and* ITL SLOs), not peak throughput — and warns disaggregation *hurts* when TTFT is the binding constraint or the KV fabric is slow (their PCIe L40S test added ~1.3 s per 8k-token KV transfer; RDMA/NVLink assumed in production). `kv_load_failure_policy` (`fail` vs `recompute`) and `kv_lease_duration` are the knobs to tune. For production routing the guide points to llm-d or NVIDIA Dynamo, not the example proxy.
- **SGLang**: PD-disaggregation is built-in with `sgl-router` load balancing; transfer backends are mooncake (default) / nixl / mori / ascend. Notably, its `--disaggregation-decode-allocation-policy prefill_complete` flag defers decode KV-slot reservation until prefill finishes — a memory-placement concern Prism's memory-aware decoder placement addresses from the same prefill-pass signals.
- **AWS SageMaker HyperPod DPD**: vLLM Production Stack router + LMCache-over-NIXL/EFA; router applies a token threshold to skip disaggregation for short prompts, and offers per-prefiller strategies `prefixaware`, `kvaware`, `session`, `roundrobin` — Prism's semantic-aware router is a learned/compact-representation generalization of `prefixaware`+`kvaware`.

Watch for: whether "one prefill pass feeds both routers" appears in vLLM/SGLang router roadmaps or follow-up work from the DistServe/LMCache cluster.

## References
- Paper: https://arxiv.org/abs/2612.14893
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.14893
- vLLM disaggregated-serving guide (goodput framing, transfer cost): https://vllm.ai/blog/2026-09-29-disaggregated-serving-guide
- llm-d PD-disaggregation well-lit path (router scorers): https://llm-d.ai/docs/well-lit-paths/foundations/pd-disaggregation
- SGLang PD-disaggregation docs (sgl-router, allocation policy): https://docs.sglang.io/docs/advanced_features/pd_disaggregation
- AWS HyperPod DPD (routing strategies): https://aws.amazon.com/blogs/machine-learning/disaggregated-prefill-and-decode-for-llm-inference-on-sagemaker-hyperpod/
- Related in vault: `explanation-callo-invalidated-kv-speculative-decoding.md`, `reference-kvcompass-prefix-cache-discovery.md`

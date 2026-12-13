---
title: 'BraidKV: Bandwidth-Demand-Aware KV Cache Placement for Agentic LLM Serving'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: BraidKV: Bandwidth-Demand-Aware KV Cache Placement for Agentic LLM
  Serving (arXiv:2612.16196)'
source_url: https://arxiv.org/abs/2612.16196
date: 2026-12-11
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# BraidKV: Bandwidth-Demand-Aware KV Cache Placement for Agentic LLM Serving

## Overview
BraidKV changes the objective of KV-cache tiering for agentic serving: place KV by **how fast each request must load it** (bandwidth demand), not by **how soon it will be reused** (reuse probability). Under layer-by-layer overlap of KV loading with prefill, reuse probability turns out to be the wrong predictor of GPU stalls.

## Problem Statement
Agentic workloads reuse long, growing contexts across many turns, so serving systems park KV tensors in an HBM/DRAM/SSD hierarchy and overlap loading with prefill per layer. Existing tier-placement policies keep the most-likely-to-be-reused KV in the fastest tiers — but a lower-tier hit only stalls the GPU when loading falls behind computation, so the soonest-reused KV isn't necessarily the one that needs the fastest tier.

## Key Contribution
- Reframes KV placement as a **loading-rate requirement** problem.
- **Per-request KV splitting across tiers** so concurrent loads keep pace with prefill.
- Loading-time budget **predicted from the request's tool call** — agentic workloads expose their own future via tool semantics.
- Splits chosen for minimal fast-tier occupancy; eviction targets blocks that add least stall under contention; eviction overlaps loading, enabling **replica-free** KV storage.

## How It Works (enriched)
- **Tool-aware demand prediction**: most KV reuse is intra-session (next turn = cached prefix + tool-call output suffix), and tool-call *type* predicts suffix length (e.g. `rm` median 21 tokens vs `submit` 2,149). Per-type histograms of historical tool-output lengths give the next-turn suffix-length distribution.
- **Compute-time model**: prefill time fit offline as `M_C(p,s) = a·p·s + b·s² + c·s + d` (p = prefix, s = suffix; covers dense, sparse, and linear-attention/MoE models). Loading-time budget `C★ = M_C(p, s★)` where `s★` is the largest suffix whose overlap probability meets threshold `ρ` (e.g. 0.95); bandwidth demand `B★ = KVBytes(N)/C★`.
- **Cross-tier loading model**: layout `l=(h,d,x)` over HBM/DRAM/SSD with `M_L = max{T_dram(d+x), T_ssd(x)}`; SSD reads stage through DRAM and pipeline with DRAM→HBM transfers.
- **Two-phase placement**: Phase 1 *lower-tier-first* — pick the cheapest layout meeting `M_L ≤ C★`, minimizing fast-tier occupancy top-down. Phase 2 *stall-minimizing eviction* — evict the block whose demotion adds least expected GPU stall.
- **Fully-pipelined loading**: reserves one chunked-prefill worth of free HBM; reuses victim slots layer-by-layer across three CUDA streams (store/load/compute) so eviction, loading and prefill overlap → **replica-free** KV storage.

## Results
Two agentic workloads, three models: GPU stall time reduced **up to 90.7%**; mean TTFT improved **1.1–5.9×** vs. state-of-the-art systems (vLLM, Belady, CachedAttention, Strata).
- Exposed load time on Qwen3-30B (SWE trace, 300 RPM): 26.9% under vLLM → **3.4%** under BraidKV (1.8% on Qwen3.8).
- Key counter-example: Belady's oracle maximizes HBM hits (51.4%; HBM+DRAM 84.3%) yet still stalls — high fast-tier hit rate ≠ low loading overhead, the paper's core insight.
- Setup: 8× NVIDIA H20 96 GB, 1.2 TiB host DRAM, 2× 6.4 TB NVMe (13 GB/s); prefill–decode disaggregated; MoE models Qwen3-30B-A3B (full attn/GQA), Qwen3.6-35B-A3B (1:3 full:linear), Qwen3.8-Flash-125B (1:3 sparse:linear). Workloads: SWE-smith trajectories + TraceLab (Claude Code/Codex traces).
- Gains are largest on full-attention models; linear-attention layers shrink KV so placement matters less — but BraidKV still wins on the remaining attention layers.

## Relevance to Our Domain
Complements the vault's KV-offloading cluster (KVPR, Beyond The Horizon, Tonic, UltraQuantum): the tool-call-as-loading-deadline-predictor trick is agentic-serving-specific and directly applicable to agent-serving platforms like ours.

## References
- Paper: https://arxiv.org/abs/2612.16196
- Related in vault: `cloud-infrastructure/llm-serving/` (KV-offloading notes), `ai-infrastructure/agent-infrastructure/`

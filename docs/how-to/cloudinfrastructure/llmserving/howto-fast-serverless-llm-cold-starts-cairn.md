---
title: Fast Serverless LLM Cold Starts by Sharing and Prewarming Startup Work (Cairn)
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Fast Serverless LLM Cold Starts by Sharing and Prewarming Startup
  Work (Cairn) (arXiv:2611.16180)'
source_url: https://arxiv.org/abs/2611.16180
date: 2026-12-20
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# Fast Serverless LLM Cold Starts by Sharing and Prewarming Startup Work (Cairn)

## Overview

Cairn is a cold-start optimization system for serverless LLM platforms. Its starting observation is brutal: on-demand worker startup takes about a minute, but **only 5–11% of that time loads model weights**. The rest is compilation, memory profiling and runtime setup — work that is either identical across servers or entirely model-independent, yet is redone by every new worker. Cairn eliminates the redundancy by sharing artifacts over a CXL memory pool and prewarming the model-independent phase.

## Problem Statement

Serverless LLM serving pays a ~60 s cold start per worker. Weight loading is a small slice; the dominant costs (engine compilation, CUDA memory profiling, runtime initialization) repeat per server even though, for the same model, every server computes the same result. Naive fixes (keep warm GPU pools, checkpoint/restore) either waste GPUs or still re-run model-independent setup.

## How to Cut Cold Starts (the Cairn recipe)

1. **Publish artifacts once.** The first server to start a given model publishes weights *and* engine artifacts (compiled kernels, profiling results) to a **CXL memory pool shared across the cluster**.
2. **Read in place.** Subsequent servers mount the shared pool and read artifacts directly, skipping re-download and re-compilation of identical work.
3. **Prewarm model-independent setup.** Maintain warm containers in which all setup that does not depend on the specific model is already completed.
4. **Swap in a template process.** When a request arrives, a pre-instantiated template process replaces the placeholder in the warm container, avoiding process-level initialization on the critical path.

## Technical Approach

Cairn decomposes the cold-start timeline into model-dependent vs model-independent phases and attack each with sharing (CXL pool for weights/engine artifacts) or prewarm (warm containers + template process). The shared-memory design exploits CXL's memory-semantic access so multiple servers consume the same artifact copy without duplicating it in local DRAM. Evaluation uses an emulated CXL pool.

## Results

- Stack: ServerlessLLM on **vLLM v0.20**, six models from **1B to 14B**, two servers sharing an emulated CXL pool.
- Cold starts **4.1×–5.2× faster** on servers with no local checkpoint.
- **Median TTFT on a request stream reduced by 64%**.

## Relevance to Our Domain

For any self-hosted, bursty LLM endpoint (spiky agents, CI-triggered inference, per-tenant models), this is a concrete tuning playbook: profile your cold-start breakdown first — if weights are &lt;20% of it, caching weights alone is the wrong lever; target compilation/profiling reuse instead. Even without CXL hardware, the principle "publish identical setup artifacts once, prewarm model-independent work, swap template processes" transfers to snapshot/restore and warm-pool designs.

## Industry Landscape (added 2026-12-20, KB Zookeeper enrichment)
Cairn's "share/prewarm the model-independent phase" thesis parallels 2025–2026 production systems, which mostly attack the problem via **snapshot/restore** rather than cross-server artifact sharing:
- **Modal** — GPU memory snapshots (alpha 2025): saves a container's CPU-memory + GPU state after warmup so restore skips init; plus a content-addressable container filesystem with lazy FUSE block loading for sub-second volume access.
- **RunPod FlashBoot** — instead of tearing down idle workers, snapshots the worker's **process state** so the next request restores it; reported to cut vLLM cold starts to ~90 s on serverless.
- **AWS Lambda SnapStart** — microVM snapshot/restore pattern (pre-LLM origin, now cited in serverless-GPU comparisons).
- Independent benchmarking (Cerebrium, six-workload suite): snapshot restore cut cold starts **~71% on average** — same order as Cairn's 4.1×–5.2× on the no-local-checkpoint path, but note snapshots still pay per-instance state capture whereas Cairn shares artifacts **across** servers via CXL.
Practical reading: for self-hosted stacks without CXL, adopt the decomposition first (profile the cold-start timeline; if weights &lt;20%, target compilation/profiling reuse), then pick per-infra: process/memory snapshots (Modal/FlashBoot-style) are the closest commodity equivalent of Cairn's template-process swap.

## References

- Paper: https://arxiv.org/abs/2611.16180
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.16180
- Related KB note: `cloud-infrastructure/llm-serving/explanation-batch-makespan-llm-agent-workloads.md`
- Industry: Modal GPU memory snapshots & content-addressable FS docs; RunPod FlashBoot vLLM cold-start write-up; Cerebrium serverless-GPU cold-start benchmark (2026)

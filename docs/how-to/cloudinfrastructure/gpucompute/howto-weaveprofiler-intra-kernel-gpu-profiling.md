---
title: 'WeaveProfiler: Automated Intra-Kernel GPU Profiling for Modern AI Workloads'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: gpu-compute
source: 'arXiv: WeaveProfiler: Automated Intra-Kernel GPU Profiling for Modern AI
  Workloads (arXiv:2612.06990)'
source_url: https://arxiv.org/abs/2612.06990
date: 2026-12-07
keywords:
- knowledge-base
- gpu-compute
- cloud-infrastructure
- how-to
---
# WeaveProfiler: How to Get Per-Warp Timelines Inside Complex GPU Kernels

## Overview
Warp-specialized, deeply pipelined GPU kernels — the shape of modern AI kernels — need **per-warp timelines** to optimize, and vendor hardware profilers don't provide them. Existing software intra-kernel profilers fail three ways: they require **manual probe placement** (and automating it with free-form LLM code edits is error-prone with unchecked trace correctness); they treat **asynchronous operations as synchronous**, hiding in-flight pipeline depth and wait stalls; and their instrumentation's register/shared-memory footprint causes **spills and occupancy drops** that distort what they measure. WeaveProfiler is an **agent-native** framework that fixes all three, producing validated warp-level timelines automatically.

## Problem When to Use
You need intra-kernel timelines to debug a warp-specialized or pipelined kernel (CUDA C++, HIP C++, Triton, CuTeDSL, on NVIDIA or AMD), or you are building an **AI coding agent** that optimizes such kernels and needs instrumentation that runs automatically and reliably rather than through hand-placed probes.

## Steps
1. **Let an LLM identify the stages** of the kernel (the warp roles, pipeline phases, async op sites) — stage identification only, *not* code generation for probes. This is the first decoupling: LLM judgment stays out of the probe-emission path.
2. **Inject probes deterministically** from the stage model (the second decoupling): probe code is emitted by a fixed tool, not free-form LLM edits, so trace structure is reproducible.
3. **Pair every asynchronous operation with the wait that completes it**, within and across warps. This is what exposes **in-flight pipeline depth** and **wait stalls** — the quantities hidden by profilers that model async ops as synchronous.
4. **Keep instrumentation cheap**: each warp's write position lives in a single register; no shared-memory buffer — avoiding spills and occupancy drops that would perturb the very pipelining being measured.
5. **Close the loop with validation** — automatically validate trace correctness before trusting the timeline (the third decoupling: injection vs. validation).
6. **Read the timelines for idle bubbles and serialized communication** and feed them to the kernel optimizer (human or coding agent).

## Verification
- The paper validates timelines on **15 kernels** (including production kernels) at a **2.9% median overhead**.
- End-to-end proof of usefulness: the timelines guided a **1.47× speedup on an 8×H20 MoE kernel** by exposing idle bubbles and serialized communication.

## Pitfalls
- Don't let an LLM write probe code directly — unvalidated free-form instrumentation produces subtly wrong traces (the paper's core motivating failure).
- A profiler that models async ops synchronously will *look* correct while hiding pipeline depth; check that your tool pairs ops with their completion waits.
- Watch instrumentation-induced occupancy drops: if adding probes changes occupancy, the timeline is measuring a different kernel.

## Relevance to Our Domain
The KB tracks AI coding agents optimizing kernels (verified Trainium kernel generation, TensorLean kernel verification) and megakernel/warp-scheduling work. WeaveProfiler supplies the missing observability layer for that loop: agent-native, validated per-warp timelines make kernel-optimizing agents measurable rather than guesswork, across both NVIDIA and AMD stacks and four kernel DSLs.

## See Also
- `cloud-infrastructure/gpu-compute/explanation-weave-warp-scheduling-moe-megakernels.md`
- `cloud-infrastructure/gpu-compute/how-to-tensorlean-formal-verification-gpu-kernels.md`

## References
- Paper: https://arxiv.org/abs/2612.06990
- PDF: https://arxiv.org/pdf/2612.06990
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.06990

---
title: StallRelay — Detecting Silent Hangs in Distributed LLM Training without False
  Restarts
diataxis: How-to Guide
domain: ai-infrastructure
topic: gpu-cluster-operations
source: arXiv
source_url: https://arxiv.org/abs/2612.27823
date: 2026-12-19
keywords:
- knowledge-base
- gpu-cluster-operations
- ai-infrastructure
- how-to
---
# StallRelay: Separating Stall Detection from Recovery in Distributed Training

## Overview
Liu et al. (Zeyu Liu, Yunquan Zhang, Wenguang Chen, Guangming Tan, Xiang Gao, Boyang Zhang, Jun Sun, Fangming Liu, Daning Cheng; arXiv:2612.27823, cs.DC, submitted 2026-12-17) address "hanging" failures in large-scale distributed training: processes stay alive but iterations stop progressing. Their system, StallRelay, decouples *system-level* layered hang detection from *application-level* recovery decisions, treating missing observations as a first-class "unknown" state instead of silently classifying them as normal or faulty. Evaluated on NVIDIA A800 GPUs **and Ascend 910B4 NPUs** — one of the few hang-detection papers with non-NVIDIA hardware coverage.

## When to Use This
You run distributed training on GPU/NPU clusters (e.g., A800, Ascend 910B) and suffer either of: needless restarts when a monitor goes silent, or missed hangs because a timeout-based watchdog lacks coverage. Progress timeouts, the NCCL watchdog, and NVIDIA NVRx give partial coverage but conflate detection with recovery policy.

## Procedure (the StallRelay recipe)
1. **Correlate layered signals** rather than trusting one: heartbeats, phase-aware training progress, collective participation, parameter consistency, host-call status, and device-queue completion.
2. **Tri-state every rule**: each check evaluates to satisfied / unsatisfied / *unknown*. When an observation source itself fails, the verdict becomes unknown — never "normal", never "fault". This is what prevents both false restarts and lost coverage.
3. **Emit structured events** carrying run identity, target instance, evidence validity, and coverage information.
4. **Push recovery to the application**, which alone knows training phase, checkpoint freshness, and restart cost: handlers verify events, then wait, diagnose, or request a restart.
5. **Isolate detection and recovery in separate processes** so a failure in one cannot mask or block the other.

## Verification
- Notification latency for main-thread and data-loader pauses on A800 is comparable to progress timeouts, the NCCL watchdog, and NVRx.
- StallRelay additionally caught a SUM/MAX reduce-op mismatch in a metrics all-reduce that none of the compared configurations reported, at 68.6 ms median latency.
- Ablations: over-budget work vs. unavailable observation are detected independently; 14 checkpoint-based group restarts reproduce the uninterrupted reference state.
- Measured throughput overhead: 0.04–1.17% across configurations.

## Notes & Pitfalls
- The tri-state design matters most exactly when the monitoring stack itself degrades — plan for monitor failure as an in-scope event, not an edge case.
- Keep recovery handlers out-of-process; co-locating them with detection defeats the isolation property the paper relies on.

## What you already have (baseline watchdog stack, added 2026-12-19 by KB Zookeeper)
Before adopting StallRelay-style detection, know what the stock stack covers — and where it conflates detection with restart policy:
- **PyTorch NCCL watchdog**: a watchdog thread checks collective progress every heartbeat interval; on timeout it aborts the process group. Relevant knobs: `TORCH_NCCL_HEARTBEAT_TIMEOUT_SEC` (PyTorch ≥ 2.2; read the value in force from your pinned build — no numeric default is documented on the 2.14 page), and `TORCH_NCCL_ENABLE_MONITORING=0` disables automatic deadlock detection entirely (leave it on unless you have a reason).
- **Collective timeout**: Ray's hang docs note the only signal is often the PyTorch NCCL watchdog aborting after `TorchConfig(timeout_s)` — 30 minutes by default. That is the "missed hang / late restart" gap StallRelay targets.
- **NCCL Flight Recorder + RAS**: post-hoc lens for watchdog timeouts (captures the last collectives per rank; catches hangs from invalid args or ranks calling *different* collectives). Complements, does not replace, tri-state detection.
- **Debug hygiene**: `NCCL_DEBUG=INFO` can generate ~100 MB/hour logs on 8+ GPUs — keep production at `WARN` and flip to `INFO` only while actively chasing a hang.

## References
- Paper: https://arxiv.org/abs/2612.27823
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.27823?fields=title,citationCount,year
- NCCL watchdog / Flight Recorder & RAS hang triage (PyTorch 2.x env vars TORCH_NCCL_HEARTBEAT_TIMEOUT_SEC, TORCH_NCCL_ENABLE_MONITORING)
- Ray docs — "Detect NCCL hangs" (TorchConfig timeout_s default 30 min)
- Related: [[explanation-resilience-llm-inference-cloud]] (failure handling on the inference side)

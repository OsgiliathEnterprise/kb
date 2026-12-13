---
title: 'SandWeaver: A Workload-aware Sandbox Service for Post-training Coding Agents'
diataxis: Explanation
domain: ai-infrastructure
topic: agent-infrastructure
source: 'arXiv: SandWeaver: A Workload-aware Sandbox Service for Post-training Coding
  Agents (arXiv:2612.11230)'
source_url: https://arxiv.org/abs/2612.11230
date: 2026-12-08
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- explanations
---
# SandWeaver: A Workload-aware Sandbox Service for Post-training Coding Agents

## Overview
SandWeaver (Yao, Banka, Windesheim, Renggli, Venkataraman, Klimovic — ETH Zurich / Wisconsin) is a **workload-aware sandbox service for RLVR post-training of coding agents**. When you train coding agents with reinforcement learning with verifiable rewards, every rollout needs a CPU sandbox to execute agent commands and verify solutions — and sandbox provisioning becomes a first-order training-efficiency problem: **under-provisioned CPU/memory stalls expensive GPU model execution; over-provisioning wastes money**. Existing sandbox platforms use manual configuration or generic resource management blind to RLVR workload structure.

## Workload Characterization (the key insight)
The authors characterize RLVR coding workloads and find a exploitable schedule structure: each rollout **alternates** between
1. **LLM inference** (GPU side),
2. **latency-sensitive interactive commands** (agent shell interactions — must be fast, they block the rollout), and
3. **resource-intensive verification tasks** (test suites, builds) which are **independent and deferrable** until their rewards are actually needed for training.

Interactive execution and verification do not need to share the same latency budget or resource envelope.

## System Design
SandWeaver exploits that distinction by:
- **decoupling interactive execution from verification**,
- **prioritizing latency-sensitive commands** ahead of bulk verification,
- **dynamically adapting sandbox resource allocation and CPU capacity to rollout demand** rather than fixed profiles.

## Results
On live asynchronous **SWE-bench Pro** rollouts: end-to-end **throughput per dollar +34% over AgentEnv** and **+78% over Kubernetes with Vertical Pod Scaling (VPA)**. On **SWE-bench Multilingual** (100 tasks, 8 languages, ≤10 workers of 8 vCPU/16 GiB): **1.14× usable trials/hour vs AgentEnv with 17% fewer worker-hours** — K8s+VPA books every sandbox at its image's P90 peak for its whole lifetime, filling the fleet's bookings long before memory fills; AgentEnv reaches similar density only by overcommitting into memory pressure.

## Scale Context (why this matters)
Kimi-K3 reports >50M sandbox instances from >1M environment images; DeepSeek scales to >380k concurrent sandboxes at 5k creations/s, with one sandbox-service unit consuming >250 TB DRAM; Modal reports 1M concurrent environments. At that scale the CPU-side sandbox fleet, not GPU, is the cost lever. Implementation primitives: Firecracker/gVisor-class isolation, a pool of preconfigured network namespaces for cold-start reduction, and a lightweight **vsock-based guest agent** for exec/file/lifecycle. Memory admission is **statistical**: sandboxes are booked by role-and-age footprint statistics (μ, σ per bucket, plus a z·σ·√(μ/M_w) multiplexing margin) instead of per-sandbox peaks.

## Relevance to Our Domain
- Speaks directly to anyone self-hosting **agentic RL training** (our agent-training / ml-ops topics): the GPU-idle bottleneck in RLVR is often CPU-side sandbox provisioning, and VPA-style generic autoscaling is demonstrably the wrong tool — workload semantics (deferrable verification) beat generic metrics.
- The interactive-vs-verification split is reusable outside training: **CI for coding agents** and eval harnesses can defer heavy verification the same way, since reward/verdict consumers tolerate latency that interactive agent steps cannot.
- Baselines are informative on their own: AgentEnv (purpose-built agent sandbox) and K8s+VPA are the reference points future sandbox schedulers will need to beat.

## References
- Paper: https://arxiv.org/abs/2612.11230 (cs.DC)
- Related in vault: `cloud-infrastructure/llm-serving/how-to-fast-serverless-llm-cold-starts-cairn.md`, ai-machine-learning/agent-training topic

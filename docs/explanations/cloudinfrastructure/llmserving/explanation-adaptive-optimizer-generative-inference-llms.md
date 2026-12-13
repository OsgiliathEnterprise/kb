---
title: Toward an Adaptive Optimizer for Generative Inference with Large Language Models
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Toward an Adaptive Optimizer for Generative Inference with Large Language
  Models (arXiv:2612.05420)'
source_url: https://arxiv.org/abs/2612.05420
date: 2026-12-03
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Toward an Adaptive Optimizer for Generative Inference with Large Language Models

## Overview
This is a position/vision paper arguing that LLM inference needs a new kind of **adaptive optimizer** — one built on a clean separation between the *logical* description of a generation workload and its *physical* execution plan. The authors contend that today's inference systems bake too much hardware- and workload-specific logic into a single monolithic pipeline, which limits their ability to adapt as workloads and heterogeneous hardware change. Their proposal is to introduce an optimizer layer that reasons about the computation at the logical level and then re-plans the physical execution dynamically at runtime.

## Problem Statement
LLM inference is compute-intensive and riddled with sequential dependencies (autoregressive token generation, KV-cache growth, batching dynamics). Current serving systems offer limited adaptivity: a scheduling or parallelism strategy tuned for one workload or one GPU family often degrades when either changes. The root cause the paper identifies is the **tight coupling of logical and physical execution** — because the system's notion of "what to compute" is entangled with "how/where to run it," adapting to new conditions requires re-engineering rather than re-planning.

## Key Contribution
- **A design argument:** introduce an *adaptive optimizer for generative inference* that decouples logical from physical execution, so the same workload can be re-expressed onto different hardware or scheduling regimes without rewriting the model code.
- **Two-layer architecture:**
  - *Logical layer* — a high-level representation of the computation graph that captures semantic structure and data dependencies (what is computed and in what order), independent of any device.
  - *Physical layer* — the concrete execution plan instantiated on specific heterogeneous hardware resources (where and how it runs).
- **Adaptive planning:** a runtime mechanism that dynamically selects optimal strategies based on observed conditions — workload characteristics (sequence length, batch shape, arrival pattern) and resource availability — re-planning the physical layer as those conditions shift.
- **Stated benefits:** improved performance across diverse workloads and hardware configurations, and a foundation for more efficient, portable inference systems.

## Technical Approach
The core move is to insert an optimizer between the model's logical computation graph and the hardware, mirroring the classic compiler split of IR (intermediate representation) from code generation. The logical layer stays stable and device-agnostic; it encodes the dependencies of generative decoding (attention over the KV cache, sampling, batching). The physical layer is a *plan* — a mapping of that graph onto devices, memory layouts, and scheduling decisions. At runtime, an adaptive planner watches workload and resource signals and re-selects or re-parameterizes the physical plan (e.g., changing parallelism degree, batch policy, or kernel choices) without touching the logical graph. The value is portability plus adaptivity: one logical description, many optimal physical realizations.

## Results
As a vision paper, the contribution is architectural rather than a benchmark sweep: it lays out the two-layer abstraction and the adaptive-planning loop, and argues (with supporting analysis) that this separation yields measurable performance gains across workloads and hardware and provides a reusable substrate for future inference systems.

## Relevance to Our Domain
Directly relevant to LLM serving infrastructure. The logical/physical split is the same principle behind modern query compilers and ML compilers, applied to generative decoding — a useful lens for evaluating serving stacks that hard-code scheduling. It complements our notes on adaptive dispatch, budget-coordinated routing, and predictive agent-serving scheduling, all of which are special cases of "re-plan the physical layer at runtime."

## Related Notes
- [Cap-and-Track: Refusal-Driven Dispatch](explanation-cap-and-track-refusal-driven-dispatch.md) — runtime re-planning of request dispatch.
- [CoordRoute: Budget-Coordinated Model Routing](explanation-coordroute-budget-coordinated-model-routing.md) — workload-aware routing as a physical-layer decision.
- [Batch Makespan for LLM Agent Workloads](explanation-batch-makespan-llm-agent-workloads.md) — scheduling objective under agent workloads.
- [Presage: Predictive Scheduling for Agent Serving](explanation-presage-agent-serving-predictive-scheduling.md) — predictive re-planning of the serving plan.

## References
- Paper: https://arxiv.org/abs/2612.05420
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.05420

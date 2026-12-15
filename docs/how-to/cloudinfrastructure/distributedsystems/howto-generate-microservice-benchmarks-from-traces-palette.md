---
title: Palette — Generating Representative Microservice Benchmarks from Production
  Traces
diataxis: How-to Guide
domain: cloud-infrastructure
topic: distributed-systems
source: arXiv
source_url: https://arxiv.org/abs/2612.20183
date: '2026-12-15'
keywords:
- knowledge-base
- distributed-systems
- cloud-infrastructure
- how-to
---
# Palette — Generating Representative Microservice Benchmarks from Production Traces

## Overview
Research on microservice systems is starved of realistic testbeds: open-source benchmarks (Sock Shop, Train Ticket style) are too small and simple, and raw production traces aren't runnable systems — they lack information like what services actually compute, and they span thousands of services that don't fit a research cluster. Palette turns distributed traces into **runnable microservice systems that preserve the properties your experiment needs**, including the headline demo: Uber's production traces compiled down to a runnable system of 14 containers.

## When to Use This
You need a benchmark that behaves like a specific production system (latency distributions, dependency structure) but must run on a small testbed — e.g., evaluating a new scheduler, tracer, or caching layer against realistic behavior.

## Procedure (as implemented by Palette)
1. **Infer a system topology from the trace.** Palette extracts service dependencies, request execution paths, and latency propagation from the distributed trace.
2. **Apply realization choices to the topology.** Decide, per service, how the abstract node becomes code: downscale (how many replicas / how much work), and whether a service *sleeps* (latency-shaped stub) or *computes* (does real work). These choices are how you match your experiment's requirements — an experiment sensitive to CPU contention needs computing services; one studying RPC patterns may accept sleep stubs.
3. **Compile the annotated topology into an application.** Palette emits a runnable microservice system.
4. **Steer the application toward the learned behavior.** Palette tunes runtime behavior so observed latency matches what the trace recorded.
5. **Validate fidelity.** Compare latency behavior against the original application — Palette's clones match original latency profiles, *including under injected latency* (the clone's behavior degrades the same way when you perturb it, which is the strongest fidelity signal).

## Evidence of Correctness
- Latency-behavior match with original applications, preserved under fault/latency injection.
- Uber production traces → runnable system downscaled to 14 containers, retaining structural and latency properties.

## Pitfalls
- Traces lacking semantic info (what services compute) force sleep-stub choices; if your experiment depends on computation side effects, you must add compute realization manually.
- Downscaling changes contention regimes — validate that the properties your experiment measures survive compression (Palette's realization choices exist precisely to make that tradeoff explicit).

## Relevance to Our Domain
Gives the systems-evaluation side of our KB a reproducible recipe: instead of hand-crafting toy topologies, derive benchmarks from real traces with explicit, documented realization decisions. Useful for anyone benchmarking serving stacks, service meshes, or chaos tooling. Cross-link: microservice troubleshooting guides, latency debugging playbooks.

## References
- Paper: https://arxiv.org/abs/2612.20183 (arXiv:2612.20183, cs.DC, submitted 2026-12-12)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.20183

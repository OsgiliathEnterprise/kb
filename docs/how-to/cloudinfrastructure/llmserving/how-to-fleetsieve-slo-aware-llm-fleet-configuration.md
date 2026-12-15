---
title: FleetSieve — Decision-Critical Profiling for SLO-Aware LLM Fleet Configuration
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: arXiv
source_url: https://arxiv.org/abs/2608.19659
date: 2026-08-20
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# FleetSieve — Decision-Critical Profiling for SLO-Aware LLM Fleet Configuration

## Overview

Choosing tensor-parallel (TP) degrees and replica counts for an LLM serving fleet is hard because performance is *not* monotonic in TP and the feasible choice changes with load. Exhaustive profiling resolves the uncertainty but measures many configurations that never affect the final resource allocation. FleetSieve is a decision-critical profiling method that measures only the configurations expected to change a resource-coupled, SLO-aware fleet decision, and stops as soon as the remaining decision gap falls below a tolerance.

## Problem Statement

- LLM fleet performance is non-monotonic in TP degree, so "bigger TP is always better" heuristics fail
- The optimal TP/replica choice is load-dependent
- Exhaustive profiling is expensive and wastes measurement budget on configurations that don't affect the final allocation

## Key Contribution

- **Decision-critical measurement selection**: profile configurations according to their expected effect on the final resource-coupled, SLO-aware decision, not uniformly
- **Joint capacity + tail-latency model**: FleetSieve models capacity and tail latency together, so it avoids picking a configuration whose p99 completion time violates the SLO
- **Conservative vs. optimistic allocation comparison**: stop when the remaining gap between the two allocations is below a specified tolerance
- **Measured efficiency**: on a fixed H100 grid for a 31B open-weight model, FleetSieve reaches the oracle aggregate decision at 22,200 GPU-seconds — 6.9% less than uniform random profiling in the fixed comparison

## Technical Approach

1. Define the fleet decision as resource-coupled and SLO-aware (capacity + tail latency jointly)
2. Rank candidate measurements by expected effect on the final allocation
3. Measure only the decision-critical subset
4. Compare conservative and optimistic allocations; stop when the decision gap is below tolerance
5. Validate against boundary-repeat and BurstGPT measurements, which support the observed load-dependent tail-latency mechanism

## Results

- On a fixed H100 grid (31B open-weight model): FleetSieve reaches the oracle aggregate decision using **22,200 GPU-seconds**, 6.9% less than uniform random profiling in the fixed comparison
- Across 200 random reveal orders: mean saving over random profiling is **5.4%** (95% bootstrap CI 3.5–7.2%)
- Fixed-comparison saving is **21.5% for Chat** (FleetSieve does not use the fewest GPU-seconds for Code)
- Joint capacity+tail modeling avoids a configuration whose **46.4-second completion p99** violates a 30-second SLO
- In a 16-GPU allocation, an incorrect sparse-profile decision loses up to **1.93 requests/s** and **12.4 percentage points** of max-min fulfillment

## Relevance to Our Domain

FleetSieve slots into the LLM Serving / ML-Ops topic alongside the KB's serving-infrastructure notes:

- **Profile by decision impact, not uniformly**: the general pattern — spend measurement budget where it can change the decision — transfers to any fleet/cluster sizing problem with non-monotonic performance
- **Model capacity and tail latency jointly**: SLO-aware sizing must account for p99, not just mean throughput; a configuration that looks fine on average can violate the tail SLO
- **Conservative/optimistic stopping rule**: comparing two allocations and stopping when the gap is small is a cheap, general way to know when further profiling isn't worth its cost

## Related Work (enriched 2026-12-15)

- **Tangram** (arXiv:2606.16907) — decouples parallelization decisions from GPU heterogeneity, the complementary problem: FleetSieve picks TP/replica configs on a fixed grid; Tangram handles heterogeneous fleets where the hardware mix is the free variable.
- **NVIDIA Tensor Flop Utilization (TFU)** — fleet-wide efficiency metric (share of peak Tensor Core throughput achieved per job); a natural post-decision KPI to validate that a FleetSieve-chosen configuration actually delivers its predicted utilization in production.

## References

- Paper: https://arxiv.org/abs/2608.19659
- PDF: https://arxiv.org/pdf/2608.19659
- HTML: https://arxiv.org/html/2608.19659v1
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2608.19659
- Tangram: https://arxiv.org/html/2606.16907v1
- NVIDIA TFU: https://developer.nvidia.com/blog/measure-gpu-compute-efficiency-at-scale-with-nvidia-tensor-flop-utilization/

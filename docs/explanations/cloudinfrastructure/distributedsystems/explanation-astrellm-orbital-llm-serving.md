---
title: 'AstraLLM: Serving Multi-Turn LLM Sessions Across Orbital Data-Center Satellites'
diataxis: Explanation
domain: cloud-infrastructure
topic: distributed-systems
source: 'arXiv: AstraLLM: Serving Multi-Turn LLM Sessions Across Orbital Data-Center
  Satellites (arXiv:2611.40049)'
source_url: https://arxiv.org/abs/2611.40049
date: 2026-12-06
keywords:
- knowledge-base
- distributed-systems
- cloud-infrastructure
- explanations
---
# AstraLLM: Serving Multi-Turn LLM Sessions Across Orbital Data-Center Satellites

## Overview
With data-center power demand surging, the paper explores moving LLM serving into orbit to exploit abundant solar power. The core insight is that space breaks a silent assumption of every terrestrial serving stack: servers are stationary, so a session's KV cache can simply stay where it was computed. In orbit, the satellite holding a session's KV cache physically drifts away between user turns — the paper calls it a *drifting holder*. AstraLLM is presented as the first scheduler designed for multi-turn LLM serving across orbital data centers.

## Problem Statement
Between conversation turns, the cache-holding satellite moves. The extra latency for a single turn is minor, but naive scheduling (always follow the cache, or always pick the nearest satellite) severely overloads scarce onboard GPUs and congests inter-satellite links, degrading later requests. The scheduler must decide, per turn, both *which satellite serves the request* and *what to do with the KV cache* (keep, transfer, recompute).

## Key Contribution
- First joint satellite-selection + KV-cache-action scheduler for multi-turn LLM serving in orbital data centers.
- Congestion pricing: each candidate decision is scored by the congestion its GPU work and cache transfers would impose on *subsequent* requests, rather than just its own turn cost.
- Probabilistic traffic spreading across independent gateways to avoid gateway-level hot spots.
- Evaluated in a packet-level ns-3 simulation built from real Starlink orbital traces and production LLM workload traces.

## Technical Approach
Each turn, AstraLLM enumerates (serving satellite, KV-cache action) pairs and picks the one minimizing a price that internalizes the externality on future traffic — GPU occupancy and inter-satellite-link cache-transfer load. Independent gateways receive probabilistically distributed traffic, decoupling session stickiness from gateway capacity.

## Results
- 2.5× lower mean time-to-first-token (TTFT) vs the strongest baseline serving system.
- 1.7× and 2.3× more requests/second than SGLang and Mooncake, respectively, in the simulated constellation.

## Relevance to Our Domain
This is a stress test of assumptions in our LLM-serving and distributed-systems notes: KV-cache locality (cf. Mooncake-style disaggregated caches), session affinity, and GPU scheduling all degrade when the "rack" moves at 7.5 km/s. The congestion-pricing formulation is reusable for any geo-mobile edge/floating data-center setting, and the ns-3 + real-orbit methodology is a template for scheduling evaluation under mobility.

## References
- Paper: https://arxiv.org/abs/2611.40049
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.40049

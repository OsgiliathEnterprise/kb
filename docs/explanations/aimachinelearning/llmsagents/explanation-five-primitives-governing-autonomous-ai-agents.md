---
title: Five Primitives for Governing Autonomous AI Agents at Runtime
diataxis: Explanation
domain: ai-machine-learning
topic: llms-agents
source: arXiv
source_url: https://arxiv.org/abs/2608.26696
date: 2026-08-27
keywords:
- knowledge-base
- llms-agents
- ai-machine-learning
- explanations
---
# Five Primitives for Governing Autonomous AI Agents at Runtime

## Overview

This paper argues that governing autonomous AI agents in enterprise deployments is fundamentally a **runtime problem** — not a model-alignment problem and not a build-time problem. It derives five primitives from the questions an organization must answer before an agent action takes effect (and after): **discovery, identity, governance, attestation, and supply chain**. For each primitive it states what breaks if it is absent and why no other primitive can structurally substitute for it. The paper describes a real implementation in private pilot deployment and is unusually explicit about costs and implementation status.

## Problem Statement

Enterprise control models were built for human users and long-lived services, and the fit fails in three specific ways:

1. **Ephemeral principals**: agent identities appear and vanish faster than provisioning processes can track
2. **Model-selected actions**: what an agent may attempt is chosen by a model at runtime, not programmed in advance — so the action space cannot be enumerated up front
3. **Discovered populations**: anyone who can call an API can create an agent; the population is discovered rather than provisioned

## Key Contribution

- **Five-primitive decomposition** with per-primitive failure analysis:
  - *Discovery* — knowing which agents exist and what they claim to be
  - *Identity* — binding each agent instance to a verifiable principal
  - *Governance* — mediating actions against policy before they take effect, authorized against a **per-tenant action vocabulary**
  - *Attestation* — recording actions in a hash-linked signed ledger that third parties can verify with the vendor out of the loop
  - *Supply chain* — tracking where agent code/skills come from and whether they are trustworthy
- **Honest cost accounting**: enforcement sits on the request's critical path (latency tax); identity requires a sidecar per workload; fail-closed mediation converts availability incidents into outright denial of service
- **Explicit implementation status**: four of five primitives are built and running in private pilots; the fifth exists as separate tooling not yet integrated into the request path — deliberately kept in the set, because "a five-part decomposition that exactly matches what its authors happened to build is not a taxonomy but a description of a codebase"

## Technical Approach

The reference implementation mediates every agent action through three mechanisms:

1. **Policy mediation before effect**: an action is checked against policy *before* it takes effect (enforcement point on the critical path)
2. **Per-tenant action vocabulary authorization**: each tenant defines which actions its agents may perform; authorization is checked against that vocabulary rather than a global allowlist
3. **Hash-linked signed ledger**: every mediated action is recorded in an append-only, hash-chained, signed log — auditable by third parties without trusting the vendor

## Results

- Describes an implemented system in private pilot deployment (4 of 5 primitives live; supply-chain primitive built as standalone tooling)
- No benchmark numbers — this is an architecture paper; its contribution is the decomposition plus candid trade-off analysis rather than measured performance

## Relevance to Our Domain

A useful conceptual scaffold for anyone designing agent governance infrastructure:

- **Runtime, not alignment**: the paper's framing matters because it redirects effort from "make the model well-behaved" (alignment) and "check the code before deploy" (build-time) toward continuous runtime mediation — where the actual risk lives
- **Per-tenant action vocabularies** are a practical pattern: instead of global capability lists, each tenant scopes what its agents may do; this maps naturally onto multi-tenant agent platforms
- **The cost section is the most valuable part**: critical-path enforcement latency, per-workload sidecars, and fail-closed availability coupling are exactly the trade-offs platform teams must budget for. Any design that omits these costs is selling a fantasy
- Cross-links: complements our notes on AgentChaos (fault injection for agent systems) and AtumAI (agentic datacenter control-plane policies) — this paper covers the *governance* layer those operate under

## References

- Paper: https://arxiv.org/abs/2608.26696
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2608.26696

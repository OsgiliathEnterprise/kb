---
title: 'Agentic Intelligence at the Edge: Seven-Phase Lifecycle & Orchestration Taxonomy'
diataxis: Explanation
domain: cloud-infrastructure
topic: edge-compute
source: 'arXiv: Agentic Intelligence at the Edge: Lifecycles, Orchestration, and System-Level
  Challenges (arXiv:2612.18928)'
source_url: https://arxiv.org/abs/2612.18928
date: 2026-12-11
keywords:
- knowledge-base
- edge-compute
- cloud-infrastructure
- explanations
---
# Agentic Intelligence at the Edge: Lifecycle & Orchestration Taxonomy

## Overview
A system-level survey of what it takes to **operationalize autonomous agents on edge infrastructure**, distinct from the usual "run a small model on a gateway" framing. Its organizing artifact is a seven-phase operational lifecycle plus an orchestration taxonomy, and its recurring thesis: edge agent orchestration is not a scheduling problem but a **holistic lifecycle-management problem** under latency, energy, and connectivity constraints.

## The Seven-Phase Lifecycle
1. **Instantiation** — define goals/utility, architecture (planner, memory, tools), initial policy (prompt/model/workflow), security identity.
2. **Deployment** — placement on the cloud–edge–device continuum; CPU/GPU/memory allocation, tenant isolation, cold-start management.
3. **Runtime operation** — the sense → decide → act → feedback decision cycle.
4. **Adaptation** — validated updates to policy, prompts, memory, models; online learning, A/B behavioral refinement.
5. **Migration** — moving execution between heterogeneous nodes with state/context/memory transfer and consistency guarantees.
6. **Resilience & recovery** — drift/anomaly detection, self-healing, degraded-mode operation, task redistribution, fallback policies.
7. **Retirement** — graceful shutdown, **credential revocation**, state/log archiving, audit & compliance. Explicitly flagged as the **weakest-covered phase in the literature** — and the most security-relevant one for us.

## Orchestration Strategy Selection (from the survey)
| Scenario | Preferred architecture |
|---|---|
| Real-time control | Edge-first (minimize latency) |
| Global optimization | Cloud-centric (central planner) |
| Dynamic environments | Cloud–edge hybrid |
| Mobile nodes | Hierarchical (mobility + state migration) |
| Fault-prone environments | Decentralized (no single point of failure) |
| Multi-agent collaboration | Federated (distributed coordination) |

A recurring two-tier pattern: cloud handles meta-reasoning, intent decomposition, policy arbitration; edge handles execution and local optimization.

## Key Gaps Identified
- Very few genuinely **edge-centric** orchestration works; most are cloud-centric with edge as an execution tail.
- Constraint-awareness (latency, energy budget, intermittent connectivity) rarely closes the loop on the *decision cycle* itself.
- Evaluation practice is weak: no common metrics tying quality, latency, cost, and resilience together.
- Lifecycle-linked orchestration (transition triggers, recovery-aware reorganization, retirement governance) is largely absent.

## Relevance to Our Domain
Provides the vocabulary and checklist for our agent-infrastructure and edge coverage: when deploying fleets of agents near devices, plan beyond runtime — credential lifecycle revocation at retirement, migration-consistency, and degraded modes are first-class requirements. Pairs with our agent-platform reference material and complements [[explanation-agent-containment-stack]] from an availability/governance angle.

## References
- Paper: https://arxiv.org/abs/2612.18928
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.18928?fields=title,citationCount,year
- Related in vault: `cloud-infrastructure/edge-compute/`, `cloud-infrastructure/agent-platforms/`, `ai-machine-learning/agent-architecture/`

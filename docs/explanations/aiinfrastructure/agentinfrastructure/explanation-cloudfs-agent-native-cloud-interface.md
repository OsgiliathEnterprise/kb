---
title: CloudFS — An Agent-Native Filesystem Interface for Cloud Infrastructure Management
diataxis: Explanation
domain: ai-infrastructure
topic: agent-infrastructure
source: 'arXiv: CloudFS — An Agent-Native Filesystem Interface for Cloud Infrastructure
  Management (arXiv:2612.23711)'
source_url: https://arxiv.org/abs/2612.23711
date: 2026-12-16
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- explanations
---
# CloudFS — An Agent-Native Filesystem Interface for Cloud Infrastructure Management

## Overview
LLM agents are now capable enough to operate cloud infrastructure, but the interface is wrong: SDKs and CLIs expose parameter-heavy, inconsistent verbs that force the agent to learn cloud semantics implicitly. CloudFS rebrands the cloud control plane as something agents already know — a filesystem. Cloud resources become paths, lifecycle operations become file operations, drift and change detection are read off native file metadata, and a built-in permission layer plus event bus make the whole surface inspectable.

## Problem Statement
Three obstacles block autonomous cloud ops: (1) agents must infer resource semantics from API shapes designed for humans/programs, (2) there is no uniform representation spanning heterogeneous services, and (3) agent-initiated changes are hard to control and audit. CloudFS targets all three with a single abstraction.

## Key Contribution
- **Resource-as-file mapping**: cloud resources exposed as filesystem paths with lifecycle operations expressed as file operations — agents compose familiar primitives (`ls`, `cat`, `mv`) instead of per-service SDK calls.
- **Native drift/change detection**: standard file metadata carries drift and change state, so detection needs no bespoke diffing layer.
- **Built-in permission layer and event bus**: access control and an auditable event stream are part of the interface, not bolt-ons.
- **Evaluation on cloud resource management and incident response**: agent tasks complete with higher fidelity and lower token consumption than SDK/CLI-based baselines.

## Technical Approach
The design follows a strict capability-separation rule: LLMs reason and plan; CloudFS executes every state change. That split enables deterministic execution, reproducible audit, and fine-grained control at the operation boundary — the same "choke point" principle our guardrail notes emphasize, applied to the cloud-control-plane interface. The event bus gives humans (and auditors) a native stream of agent actions.

## Results
Demonstrated across cloud resource management and incident-response scenarios, the filesystem abstraction improves task fidelity and reduces token consumption — evidence that interface design, not just model quality, governs agent effectiveness on infrastructure work.

## Relevance to Our Domain
Sits squarely in our agent-infrastructure line (OpenRCA, K8s agent operations, x402 for payments): the "make the control plane look like a filesystem" pattern is a general recipe for agent-native tool surfaces — reduce the agent's learned API surface, put policy and audit at the execution choke point, and keep the model out of the write path. Worth citing whenever we discuss MCP tool design for infra automation.

## References
- Paper: https://arxiv.org/abs/2612.23711
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.23711

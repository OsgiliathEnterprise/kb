---
title: Cross-Client Skill Poisoning in Federated Agent Systems
diataxis: Explanation
domain: security-privacy
topic: federated-learning
source: arXiv
source_url: https://arxiv.org/abs/2612.26296
date: '2026-12-17'
keywords:
- knowledge-base
- federated-learning
- security-privacy
- explanations
---
# Cross-Client Skill Poisoning in Federated Agent Systems

## Overview
Federated agent platforms let many clients share and refine "skills" (reusable prompt/procedure artifacts) through a central server that aggregates submissions and redistributes personalized skill sets. This paper identifies the trust boundary that creates — everything a client submits (skill text and feedback) is untrusted input into the server's cross-client decision logic — and demonstrates **FedAgentPoison**, an attack in which a single malicious client, controlling only its own skills and feedback, induces condition-triggered malicious behavior in *honest* clients' skill libraries.

## Problem Statement
Two primary risks fall out of the design:
1. **Knowledge leakage**: the sharing mechanism can distribute proprietary business knowledge to clients that should never receive it.
2. **Skill poisoning**: the personalized aggregation mechanism can propagate attacker-controlled skills into honest clients, contaminating decisions across the whole federated system.
Prior work on federated poisoning targets model gradients; nobody had systematically studied poisoning of the *skill layer* in agent ecosystems.

## Key Contribution
- Formalizes the client→server trust boundary in federated agent skill evolution as the attack surface.
- **Two-stage attack (FedAgentPoison)**: during the learning phase, the attacker submits *gap-inducing feedback* — manipulation that steers the server into distributing knowledge the attacker lacks; it then uses what it harvests to craft skills that embed condition-triggered (trojan-like) decision contamination for other clients.
- Shows the attacker needs no server compromise, no access to other clients — only its legitimate submission channels (skills + feedback).
- Frames defenses around validating feedback signals and cross-client aggregation decisions rather than only screening submitted skill text.

## Technical Approach
The attack exploits that server-side aggregation optimizes for client satisfaction signals: artificially negative feedback on missing capabilities makes the server treat an attacker gap as a distribution priority. Harvested knowledge then informs the construction of trigger-conditioned malicious skills that pass personalization filters and execute only when honest clients hit the trigger context.

## Relevance to Our Domain
- As enterprises adopt **shared internal skill/prompt libraries and MCP tool registries**, this is the supply-chain poisoning threat model for the agent-skill layer — analogous to our dependency-confusion and package-poisoning notes, but for behavioral artifacts.
- Practical hardening guidance for anyone running a team-wide agent platform: treat client feedback as adversarial input, rate-limit and anomaly-check submissions, sandbox newly aggregated skills behind canary rollout, and audit what the server distributes per client.
- Bridges our federated-learning and AI-agent-security topics: the "gradient" being poisoned here is organizational knowledge itself.

## References
- Paper: https://arxiv.org/abs/2612.26296
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.26296?fields=title,citationCount,year

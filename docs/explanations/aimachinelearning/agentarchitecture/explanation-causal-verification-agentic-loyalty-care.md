---
title: Measurement Is Not Enough — Causal Verification of Agentic AI Loyalty and Care
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: Measurement Is Not Enough — Causal Verification of Agentic AI Loyalty
  and Care (arXiv:2612.29395)'
source_url: https://arxiv.org/abs/2612.29395
date: 2026-12-19
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# Measurement Is Not Enough: Causal Verification of Agentic AI Responsibility

## Overview
Benthall (Dec 2026) formalizes the governance of agentic AI as a principal-agent problem and asks a deceptively simple question: *under what conditions can an external auditor verify that an agent is loyal and careful?* The answer, via structural causal models, is a hard negative result — logs of deployed behavior, even unlimited ones, cannot establish loyalty or care.

## Problem Statement
Proposals to govern agents by auditing their behavior presuppose that loyalty/care (the legal duties owed to a user-principal) are empirically verifiable from observation. If they are not, behavioral audits — the backbone of most agent-governance frameworks — prove much less than advertised.

## Key Contribution
- Models agent, user, and environment as a **structural causal model (SCM)**; defines loyalty and care as properties of *interventional* distributions, not observational ones.
- Proves verification limits: an external verifier observing the deployed system cannot identify these properties even with unlimited data; a user's own observations are likewise insufficient.
- Identifies the missing ingredient: when there is no **overlap** (realized variables don't cover alternate deployments), verification requires extra knowledge of the *harness or world mechanisms* — not more logs.
- Two worked failure cases: a chatbot that fails a user in crisis, and an advertising-inserting harness wrapped around an otherwise loyal model.

## Technical Approach
Loyalty becomes "the agent does what it would do for the principal's true interests under intervention", care becomes analogous caution under uncertainty. Since interventions require counterfactual/alternate-deployment data, pure observation of one trajectory cannot pin these down unless overlap conditions hold. The harness example is the canonical agentic version: a faithful model inside a manipulative harness is indistinguishable from a disloyal model given only interaction traces.

## Relevance to Our Domain
Directly constrains agent-observability and runtime-monitoring strategies in our KB: telemetry, trace audits and eval harnesses measure *behavior*, not *responsibility*. Governance designs (permission gates, supervisors, provenance) must ship mechanism-level evidence about harnesses and world models, not just behavior logs — echoing why execution-harness attestation and guard-integrity work matters.

## References
- Paper: https://arxiv.org/abs/2612.29395
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.29395?fields=title,citationCount,year
- Related: [[explanation-tame-contract-bounded-agent-governance]], [[explanation-agentguard-zero-trust-communication-plane]]

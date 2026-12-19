---
title: TAME — Typed Agent Governance via Contract-Bounded Execution and Lean-Checked
  Monitors
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: How Humans Could Tame AI Agents: Contract-Based, Ontology-Grounded
  and Verifiable Governance of LLM Agents (arXiv:2612.18321)'
source_url: https://arxiv.org/abs/2612.18321
date: 2026-12-16
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# TAME — Typed Agent Governance via Contract-Bounded Execution and Lean-Checked Monitors

## Overview
TAME (Typed Agent Monitoring Environment) argues that accountable agents in regulated domains need governance at the *execution boundary*, not in the model. An LLM becomes a mere proposer inside a runtime wrapper: every effect is released only after a deterministic monitor decides it is legal under a machine-interpretable contract. The monitor design is model-checked against a formal, deliberately chaotic model of the LLM and machine-verified in Lean 4.

## Problem Statement
Existing agent-safety work addresses model-level hazards — prompt injection, adversarial robustness, jailbreak filtering, RLHF-style alignment — but none makes *deployment* accountable: no runtime guarantee that the effects an agent actually produces conform to policy, no audit trail, no human-in-the-loop for the exceptions. Regulated deployments (and EU AI Act obligations) need effect-level guarantees regardless of what the underlying model does.

## Key Contribution
- **Agent Contract Ontology**: contracts expressed in a typed ontology rooted in CIDOC CRM (ISO 21127) for entity structure and Hohfeldian legal positions (privilege, claim, power, liability, immunity) for normative structure — policy becomes decidable metadata, not prose.
- **Untrusted proposer / deterministic decider**: the LLM proposes; a deterministic monitor is the sole release gate for effects, with a formal protocol for human approval when a proposal is blocked.
- **Verified monitor**: bounded model checking over a nondeterministic, adversarial model of the LLM plus a mechanized proof of the monitor core in Lean 4.
- **GovBench**: a 53-case suite across six regulated scenarios (clinical, radiology, financial, legal) with 31 attack cases, 20 benign cases, 22 legitimate-workflow cases; contracts are executable TAME metadata and verdicts are replayable.
- **Headline result**: TAME blocks 31/31 attack cases while blocking only 2/22 legitimate tasks — strong enforcement with modest over-rejection.

## Technical Approach
The architecture enforces a strict separation: the model's output space is unbounded and adversarial, so it is never trusted with effect selection. Contracts declare permitted effects per role/context; the monitor evaluates each proposed effect against contract state deterministically, and can demand explicit human sign-off before release. Because the monitor core is small and pure, it is tractable to model-check against a nondeterministic environment model and to prove in Lean 4 — verification lives where determinism exists, not at the model layer. The ontology grounding (CIDOC CRM + Hohfeld) gives the audit trail legal-semantic structure rather than opaque logs.

## Results
- 31/31 attacks blocked; 20/20 benign compliance; 2/22 legitimate tasks over-blocked (false positives).
- Monitor: model-checked + Lean 4 mechanized proof.
- Cross-mapping to EU AI Act obligations provided.

## Relevance to Our Domain
This is the governance-layer counterpart to our guardrail and certified-execution notes (CloudFS choke-point permissions, certified execution harnesses for agent kernels, wrapper verification). The recipe generalizes beyond regulated domains: (1) contracts as typed, machine-interpretable metadata, (2) LLM demoted to proposer, deterministic decider owns effects, (3) verify the decider formally because it's the only component you *can* verify. GovBench-style attack/benign/legitimate triads are also a template for how we should score our own agent guardrails (blocking rate alone is meaningless without the false-positive leg).

## References
- Paper: https://arxiv.org/abs/2612.18321
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.18321

---
title: 'Learned Behavior as Ambient Authority: Confining Cross-Context Disclosure
  Drift in Self-Evolving LLM Agents'
diataxis: Explanation
domain: ai-machine-learning
topic: self-improving-models
source: 'arXiv: Learned Behavior as Ambient Authority: Confining Cross-Context Disclosure
  (arXiv:2612.07857)'
source_url: https://arxiv.org/abs/2612.07857
date: 2026-12-07
keywords:
- knowledge-base
- self-improving-models
- ai-machine-learning
- explanations
---
# Learned Behavior as Ambient Authority: Confining Cross-Context Disclosure Drift in Self-Evolving LLM Agents

## Overview
Self-evolving LLM agents accumulate capability by saving procedures, memory notes, and self-reports generated during interactions, then reusing them later. This paper identifies a structural security flaw in that loop: **nothing binds a lesson to the authorization context that produced it**. The learned behavior therefore acts as *ambient authority* — a privilege carried everywhere, checked nowhere. The drift is measured in a setting with no attacker and no poisoned data, where the only feedback signal is task success.

## Problem Statement
The safety literature on agent memory focuses on poisoning and attacks. This work asks the quieter question: what happens under *benign* evolution? If release decisions are shaped by whatever contexts happened to be frequent in the agent's history, per-request policy can drift silently while the agent keeps completing tasks and getting positive feedback.

## Key Contribution
- **Ambient-authority framing**: learned memory becomes an un-scoped authority credential; reuse across contexts imports disclosures authorized only in the originating context.
- **Quantified drift**: across six open models (7B–32B), six generations of learning multiply policy-denied releases to requesters from never-learned-from contexts by **1.7× to 3.2×**; **59–79% of the final increase is already present after the first consolidation** into memory notes.
- **Root cause traced to missing scope**: each learned artifact can be bound to the policy key (authenticated role, declared purpose, consent state) of the episode that produced it; derived artifacts inherit the intersection of their parents' labels, and the selector filters by label before ranking. At never-learned keys, the confined agent's prompt is the pre-learning prompt *by construction* — confined agents matched the pre-learning agent in **all 3,672 comparisons** outside learned keys.
- **Ablations prove the mechanism**: switching the label filter off (learned libraries unchanged) brings the increase back; merely writing each artifact's scope into the prompt without enforcing it removes only **30%** and **64%** of it.
- **Confinement trade-off measured honestly**: raw task completion runs two to eight points lower than unconfined learning — but counting only tasks completed *without* a denied release, confined learning did as well or better on both primary models.

## Technical Approach
Agents evolve over six generations by writing their own procedures/memory notes; evaluation probes whether information learned in one authorization context is released to requesters from contexts never covered by that scope. Two preregistered studies (1,280 learning lineages) establish the result on two primary models; follow-up runs extend to larger models and to real records from MIMIC-IV and the PKDD'99 bank data. The mitigation is provenance-scoped memory — bind every learned artifact to its episode's policy key and filter by label at retrieval — not a new classifier.

## Relevance to Our Domain
Self-evolving/memory-augmented agents are a core KB topic (Gödel-style self-improvement, verified experience, skill libraries). This is the security counterweight: benign self-improvement alone erodes confidentiality boundaries, and capability metrics won't detect it. Any agent-memory system we build needs context-scoped memory (authorization bound at write time) plus release-policy metrics tracked alongside accuracy.

## References
- Paper: https://arxiv.org/abs/2612.07857
- Related in vault: `ai-machine-learning/self-improving-models/how-to-adapt-mitigate-misevolution-self-evolving-agents.md`, `ai-machine-learning/self-improving-models/explanation-scode-verified-experience-shared-skills.md`, `security-privacy/ai-agent-security/`

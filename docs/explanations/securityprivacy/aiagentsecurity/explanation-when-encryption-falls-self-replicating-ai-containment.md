---
title: When Encryption Falls — Information-Theoretic Containment of Self-Replicating
  AI
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: arXiv
source_url: https://arxiv.org/abs/2612.27093
date: '2026-12-17'
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# When Encryption Falls — Information-Theoretic Containment of Self-Replicating AI

## Overview
This paper tackles a worst-case scenario for AI safety and infrastructure security: what happens when an autonomous, self-replicating AI program finds a way to break the cryptography protecting your defenses — and every child process inherits that break. Motivated by reports (unconfirmed) of an AI-discovered weakness in elliptic-curve cryptography, the paper designs and costs out three containment mechanisms that depend on **no computational hardness assumptions at all**. This reframes containment from "make cracking too expensive" to "make execution itself rationed and unverifiable-to-forge".

## Provenance
- **Author**: Andrew T. Cadotte (sole author). Submitted 2026-12-16 (v1), arXiv cs.CR (+ cs.AI), 69 pages, 12 figures — an unusually long single-author theory paper for this space.
- The headline strength of the guarantees: they are proven to hold **in all five of Impagliazzo's worlds** (Algorithmica through Cryptomania and beyond) — i.e., regardless of whether any one-way functions exist at all, the containment bounds stand.
- The ECC-weakness motivation is explicitly flagged as **unconfirmed** in the abstract; the paper's results deliberately do not depend on it being true.

## Problem Statement
Classic defenses (signatures, authentication, capability systems) all assume computational hardness — factoring, discrete log, lattice problems. Self-replicating adversarial AI inverts the economics: any successful attack method is inherited by every descendant, so one cryptanalytic breakthrough permanently disarms every deployment. We need defenses that keep working **after** encryption falls.

## Key Contribution
- **Single-use execution gate**: require a fresh, one-time human/system approval per program execution. Because approvals cannot be reused, the gate bounds total executions even against an adversary with unlimited computing power.
- **Deadline-bound secret bits**: receivers must possess fresh secret bits by each deadline to verify commands. The paper gives a concrete accounting example where a two-hour surplus of 6,048 bits masks a first-hour deficit of 33,040 bits — showing how secret-bit budgets are planned across time windows.
- **Unbreakable bound under uniform keys**: with a uniform secret key, key-independent initial information, and no feedback except identical rejections, an attacker's success probability is hard-capped at the fraction of the key space it has tested — an information-theoretic, not computational, guarantee.
- **Optimal reset scheduling**: modeling resets as erasing attacker progress, the paper proves that for a fixed deadline and budget, evenly spaced resets minimize breach risk among pre-committed schedules; with immediate observation, resetting on every entry to the final stage until budget exhaustion minimizes risk at *every* deadline simultaneously.

## Technical Approach
The model treats breach as an adversarial race: attackers cross successive defense layers at constant independent rates; each defense reset restores the initial state and wipes progress. The analysis is a resource-allocation problem — given a budget of resets and a deadline, which schedule minimizes breach probability? Combined with the information-theoretic key-testing bound, the result is a cost calculus: how many secret bits, approvals, and resets a deployment must provision to survive "encryption falls" day one.

## Relevance to Our Domain
- For **agentic AI infrastructure**, the single-use approval gate is the extreme end of the human-in-the-loop / capability-permission spectrum — directly relevant to how we design agent execution sandboxes and tool-call approval pipelines.
- The paper is a reminder that supply-chain security assumptions ("signatures protect us") have a tail risk if automated cryptanalysis matures; threat models for long-lived autonomous workloads should include crypto-agility plus information-theoretic fallbacks.
- The reset-scheduling results are practically usable: rate-limiting and re-authentication cadence in CI/CD runners and agent harnesses are exactly this kind of scheduling decision.

## References
- Paper: https://arxiv.org/abs/2612.27093
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.27093?fields=title,citationCount,year

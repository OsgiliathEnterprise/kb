---
title: Forensic Localization in LLM Multi-Agent Systems (MATracer + MAFL-Bench)
diataxis: Explanation
domain: ai-machine-learning
topic: multi-agent-systems
source: 'arXiv: Forensic Localization in LLM Multi-Agent Systems (MATracer + MAFL-Bench)
  (arXiv:2612.09438)'
source_url: https://arxiv.org/abs/2612.09438
date: 2026-12-09
keywords:
- knowledge-base
- multi-agent-systems
- ai-machine-learning
- explanations
---
# Forensic Localization in LLM Multi-Agent Systems

## Overview
When a compromised agent payload propagates through a multi-agent LLM system and a downstream agent eventually invokes an attacker-chosen tool, prevention may already have failed. This NeurIPS 2026 paper adds the missing **forensic** capability: tracing a wrong tool invocation back to its root cause — which agent was compromised, which module of it was exploited, and which exact units inside that module carry the payload.

## Problem Statement
LLM multi-agent systems widen the attack surface: an attacker compromises an externally writable module of one agent, and the malicious payload hops through inter-agent communication until a downstream agent executes a harmful tool call. Existing defenses are consistently circumvented by stronger/adaptive attacks, motivating a complementary post-hoc attribution task that prior work had not formulated.

## Key Contribution
- **Task formulation — three-level forensic localization**: jointly identify (1) the compromised *source agent*, (2) the exploited *module* within it, (3) the contaminated *units* inside that module.
- **MAFL-Bench**: the first benchmark for this task — 3 application scenarios × 4 communication structures × 12 attack instances, with **21,200 interaction logs** annotated at agent, module, and unit granularity.
- **MATracer**: a black-box forensic framework that resolves all three attribution levels via a **coarse-to-fine cascade driven by log-likelihood queries on a proxy LLM** — first the source agent, then the module, then the contaminated units — without requiring white-box model access.
- **Evidence**: outperforms ten baselines on nearly every configuration and attack, and stays robust under adaptive attacks.

## Technical Approach
Query-driven attribution: the proxy LLM scores how strongly candidate logs/units explain the observed malicious tool invocation; the cascade narrows from system-level (agent) to component-level (module) to token/unit-level contamination, reusing each coarser verdict to constrain the next finer pass.

## Relevance to Our Domain
The incident-response layer our multi-agent infrastructure lacks: our MAS notes cover prevention (Kaer replanning, signed handoffs) and failure modeling (REPA error propagation), but not post-breach attribution. MATracer's black-box design fits production agent stacks where you own logs but not model weights — an IR runbook can adopt log-likelihood cascades to answer "which agent, which module, which content" after a malicious tool call. Code/data: https://github.com/kalis757/MAFL-Bench.

## References
- Paper: https://arxiv.org/abs/2612.09438 (published 2026-12-06; NeurIPS 2026) — cross-listed cs.CR (primary), cs.AI, cs.DC, cs.IR, cs.LG; all figures cross-checked against v1 abstract 2026-12-09
- Authors: Anjun Gao, Yueyang Quan, Yufei Xia, Zhuqing Liu, Minghong Fang
- Code & benchmark: https://github.com/kalis757/MAFL-Bench — project page: https://minghongfang.com/paper/matracer/
- Related KB notes: explanation-kaer-security-aware-replanning-mas.md, explanation-repa-error-propagation-multi-agent-llm-systems.md
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.09438

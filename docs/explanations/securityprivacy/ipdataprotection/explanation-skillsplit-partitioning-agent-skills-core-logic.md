---
title: '"The Secret Is in the Sauce": Partitioning Agent Skills to Protect Core Logic'
diataxis: Explanation
domain: security-privacy
topic: ip-data-protection
source: 'arXiv: "The Secret Is in the Sauce": Partitioning Agent Skills to Protect
  Core Logic (arXiv:2612.07652)'
source_url: https://arxiv.org/abs/2612.07652
date: 2026-12-07
keywords:
- knowledge-base
- ip-data-protection
- security-privacy
- explanations
---
# "The Secret Is in the Sauce": Partitioning Agent Skills to Protect Core Logic

## Overview
Agent Skills let LLM agents reuse domain expertise — but publishing a skill publishes its *recipe*. Distributing skills fully exposes the seller's proprietary logic; hosting them entirely remotely protects the logic but pushes all computation cost onto the seller. **SkillSplit** finds the middle ground: automatically partition a skill so that its **core functionalities** (the parts that actually realize the advertised capability) stay protected on the seller side, while everything else runs locally on the buyer's agent.

## Problem Statement
A skill bundles natural-language instructions and executable scripts. Some of that content is commodity scaffolding (I/O, formatting, orchestration); a smaller part is the valuable "secret sauce" that delivers the promised capability. Today's binary choice — ship everything, or host everything — either leaks the IP or bankrupts the seller on compute.

## Key Contribution
- The **core/auxiliary separation insight**: a skill's core functionalities directly realize its advertised capabilities and can be mechanically *separated* from auxiliary operations, across both prose instructions and scripts.
- **SkillSplit pipeline**: identify core functionalities → derive **service interfaces** for them → **rewrite** the skill so protected operations are invoked on demand (remote call) while the rest executes locally.
- An **evaluation methodology for IP protection**: disabling core access should collapse the capability (proving what the "sauce" was), while enabling it should restore nearly all utility.

## Technical Approach
Automatic partitioning operates on both modalities of a skill (natural-language instructions and executable code). The rewritten skill keeps its public structure — the agent can still plan around it — but the high-value steps become opaque service calls. This local-execution-preserving design is what keeps buyer-side cost and latency low compared to full remote hosting.

## Results
Evaluated across **8 task categories, 2 agent-model combinations, 4 deployment settings**:
- **Necessity check**: disabling core access eliminates *all* observed full-task completion gains and cuts aggregate subgoal scores by **39.6%** — the protected partition genuinely holds the value.
- **Utility check**: with core access enabled, SkillSplit retains **98.5%** of the complete skill's aggregate subgoal score while reducing seller-side CPU consumption in **every** evaluated comparison.

## Relevance to Our Domain
The KB covers agent-skill *security* (malicious skill scanning, runtime CFI); this covers the other side of the trust boundary — **skill IP protection** for a marketplace economy. If the KB's agent-tooling notes assume skills are freely shareable plaintext, SkillSplit shows a viable market mechanism for paid, protected skills and defines what a skill-service interface standard would need (per-operation service derivation, on-demand invocation).

## See Also
- `security-privacy/ip-data-protection/` — data/IP leakage notes
- `security-privacy/ai-agent-security/` — skill threat-detection notes (the complementary attack-side view)

## References
- Paper: https://arxiv.org/abs/2612.07652
- PDF: https://arxiv.org/pdf/2612.07652
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.07652

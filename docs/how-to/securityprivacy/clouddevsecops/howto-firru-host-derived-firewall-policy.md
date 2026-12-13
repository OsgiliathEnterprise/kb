---
title: 'firru: A Continuous Pipeline for Making Firewall Policy Meet Practice'
diataxis: How-to Guide
domain: security-privacy
topic: cloud-devsecops
source: 'arXiv: firru: A Continuous Pipeline for Making Firewall Policy Meet Practice
  (arXiv:2612.10437)'
source_url: https://arxiv.org/abs/2612.10437
date: 2026-12-07
keywords:
- knowledge-base
- cloud-devsecops
- security-privacy
- how-to
---
# firru: Deriving Firewall Policy from Host State, Not Intent

*Pekka Pietikäinen. arXiv:2612.10437 (cs.NI; cs.CR), submitted 2026-12-07.*

## Goal
Replace aspirational, drifting firewall policy with policy **derived from the actual state of hosts**, continuously tightened by observed traffic and validated against red-team activity — as demonstrated at scale in Locked Shields 2026 (210 hosts).

## Problem Statement
In mature environments, firewall policy is written from intent, deployed only partially, and then left to drift. Nobody can say which intent is actually enforced, and gaps surface only during incidents.

## Procedure (the firru pipeline)
1. **Collect ground truth from hosts.** Inventory listening sockets on every host — containers included — and annotate each socket with its owning process.
2. **Synthesize vendor-neutral policy.** Derive a candidate policy from that host state, independent of any firewall vendor dialect.
3. **Tighten from observation.** Match the candidate against observed traffic; use the evidence to propose tightening rules.
4. **Dry-run before deployment.** Match each candidate rule against the same traffic corpus to see exactly what it *would* block before committing.
5. **Commit and compile.** Deploy committed policy and compile it into per-term BPF detectors (the pipeline also generates probe test cases; not evaluated in the paper).
6. **Measure intent vs. practice.** Match the committed policy against red-team activity: every denied attacker-service pair that still connected locates where intent failed to meet practice.
7. **Shrink the review backlog.** Use stock-image baselines to pre-approve expected sockets, so operator review focuses on genuine deviations.

## Validation & Results (Locked Shields 2026, 210 hosts)
- Network blocked **68% (736/1,089)** of red-team attacker-service pairs that the committed policy denied on a listening service on every attempt — centralized firewall included.
- Inside a zone, the **host firewall alone** blocked 26 of 79 denied pairs from internal sources.
- The management heuristic denied 71% of pairs; crucially, **no denied pair that was admitted traced to a pipeline-derived term** (false-admits came from elsewhere, not from derived policy).
- **The bottleneck is human review, not generation**: operators adopted only 52 of 232 tightening proposals.

## Notes
- Adoption rate of proposals (52/232 ≈ 22%) is the actionable KPI: tooling that shrinks review cost (e.g., stock-image baselines) moves the number more than better generation does.
- The what-if matching step (step 4) is what makes continuous tightening operationally safe.

## References
- Paper: https://arxiv.org/abs/2612.10437
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.10437

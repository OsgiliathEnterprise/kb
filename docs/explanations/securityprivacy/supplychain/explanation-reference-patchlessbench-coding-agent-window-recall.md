---
title: 'PatchlessBench: Can Coding Agents Spot High-Severity Fixes Inside the Patchless
  Window?'
diataxis: Explanation
domain: security-privacy
topic: supply-chain
source: 'arXiv: PatchlessBench: Can Coding Agents Spot High-Severity Fixes Inside
  the Patchless (arXiv:2612.13924)'
source_url: https://arxiv.org/abs/2612.13924
date: 2026-12-10
keywords:
- knowledge-base
- supply-chain
- security-privacy
- explanations
---
# PatchlessBench: Can Coding Agents Spot High-Severity Fixes Inside the Patchless Window?

## Overview
When an open-source vulnerability is fixed, the commit lands in public **before any advisory is announced**. During that interval — the **patchless window** — the fix is visible to everyone yet flagged to no one: attackers can read the commit and reverse-engineer the vulnerability, while the advisory-driven scanners defenders rely on stay silent. PatchlessBench measures whether LLM coding agents can close this gap by finding such fixes themselves.

## Benchmark Specification
| Property | Value |
|---|---|
| Task | Given 5 repositories and their 200 most recent commits, raise the high-severity security fixes hidden among them |
| Ground-truth fixes | 89 (high-severity) |
| Setting | The patchless window: fixes committed publicly, no advisory yet |
| Configurations | 8 agent configurations × 3 attempts each |
| Metrics | Recall (with precision reported alongside) |
| Motivation data | For recent high-severity fixes the window is almost always open, and most security-fix commit titles give no hint they are security fixes |

## Key Findings (lookup facts)
- **Even the best agent misses 59%** of the 89 fixes.
- **31 of the 89 fixes were never raised by any agent in any attempt** (recall ceiling well below 100%).
- Lack of code exposure is not the bottleneck: for **22 of those 31 missed fixes, at least 90% of the changed code had been displayed** to an agent at least once — the agents saw the code and still failed to recognize it as a security fix.

## Implications for Supply-Chain Operations
Commit-title heuristics fail (titles don't advertise security fixes) and simply showing agents more code does not fix recognition, so coding agents are not yet a reliable automated control for patchless-window detection. For our vulnerability-management pipeline: keep authoritative detection on dedicated signals (advisory feeds, diff triage tuned for security patterns), treat agent-based commit scanning as advisory at best, and note that the *detection gap* is asymmetric — attackers only need to read one commit, while defenders need the agent to raise it.

## See Also
- Other supply-chain references in this topic (SLSA provenance, signed update integrity).

## References
- Paper: https://arxiv.org/abs/2612.13924 (cs.AI, cs.CR; 30 pages, 12 figures)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.13924

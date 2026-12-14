---
title: Outcome Monitors — Recovery Affordances for Silent Tool Failures
diataxis: How-to Guide
domain: ai-infrastructure
topic: agent-infrastructure
source: arXiv
source_url: https://arxiv.org/abs/2608.19303
date: 2026-08-19
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- how-to
---
# Outcome Monitors — Recovery Affordances for Silent Tool Failures

## Overview

When a tool call times out, the agent sees the failure and can route around it. But a *silent* failure — a cached error page or a negative price returned in the expected format — is consumed as fact. Outcome Monitors address this class of failure: they detect violations of *outcome contracts* (properties of tool results mined from task-disjoint traces or derived from public schemas) and, on a violation, preserve the result and issue a nonbinding "receipt" that names the violated property and lists public recovery tools. The result is a recovery affordance that turns a silent bad value into something the agent can act on.

## Problem Statement

- Hard tool failures (timeouts, errors) are visible and routable; *silent* failures (plausible but wrong values in valid format) are not
- Agents currently have no general mechanism to notice that a well-formed tool result is actually a violation of what the result should have been
- Without a recovery affordance, a silent failure propagates into downstream decisions as if it were a fact

## Key Contribution

- **Outcome contracts**: properties of tool outcomes mined from task-disjoint traces or derived from public schemas, checked at the point the result is consumed
- **Nonbinding receipt**: on violation, the result is preserved (not discarded) and a receipt is issued naming the violated property and public recovery tools — the agent decides how to recover
- **Controlled ablations** that isolate which part of the receipt actually drives the improvement: removing the recovery-tool list eliminates the measured gain, while diagnostic detail and timing make no detectable difference
- **Honest limits**: on a suite transcribed from a published incident taxonomy, detection *outside* the mined contract vocabulary falls to 46%, though delivery and completion are unchanged

## Technical Approach

1. Mine outcome contracts from task-disjoint traces (or derive them from public schemas)
2. Check each tool result against the relevant contract properties at consumption time
3. On violation: preserve the result and attach a nonbinding receipt that names the violated property
4. The receipt lists public recovery tools the agent can use
5. Evaluate in frozen, prespecified benchmarks with injected failures, with controls that remove receipt components one at a time

## Results

- On ToolMaze with injected failures, Outcome Monitors raise completion from **10.9% to 28.1%** across four models in two provider families (replicated in a third)
- On tau-bench retail, completion improves by **14.0 and 12.0 points** across two tiers
- Ablations: removing the recovery-tool list kills the gain; restoring it recovers the effect — the tool list is the active ingredient
- Diagnostic detail and timing produce no detectable differences
- Detection of failures outside the mined contract vocabulary drops to **46%** (extending detection beyond the contract vocabulary remains open)

## Relevance to Our Domain

Outcome Monitors complement the agent-robustness notes already in the KB (AgentChaos injects faults; this paper provides the *recovery* side):

- **Silent failures are the real hazard**: the design principle — check outcomes, not just call success — is a transferable pattern for any agent that consumes tool results (APIs, DBs, files) where well-formed ≠ correct
- **The receipt pattern**: preserve the bad value + name the violated property + list recovery tools is a lightweight, nonbinding way to give an agent a recovery affordance without hard-failing the task
- **Ablation honesty**: the result that only the recovery-tool list matters (not diagnostic verbosity) is a useful design lesson — keep receipts terse and tool-centric
- **Known boundary**: contracts only catch violations inside the mined vocabulary; combining with AgentChaos-style fault injection gives coverage for both visible and silent failures

## References

- Paper: https://arxiv.org/abs/2608.19303
- PDF: https://arxiv.org/pdf/2608.19303
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2608.19303

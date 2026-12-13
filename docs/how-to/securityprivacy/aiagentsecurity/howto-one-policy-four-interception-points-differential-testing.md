---
title: 'One Policy, Four Interception Points: Differential Testing of Agent Governance'
diataxis: How-to Guide
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: One Policy, Four Interception Points: Differential Testing of Agent
  Governance (arXiv:2611.40820)'
source_url: https://arxiv.org/abs/2611.40820
date: 2026-12-01
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- how-to
---
# One Policy, Four Interception Points: Differential Testing of Agent Governance

## Overview
Governance layers for AI agents decide — before an action runs — whether it may run, and record why. The same logical policy can be enforced at several different interception points in the stack. This paper turns that "one policy should mean the same thing everywhere" expectation into a concrete, reproducible differential-testing procedure and applies it to a real governance system (Oathpost), quantifying how well its test suite actually catches faults at each point.

## Problem Statement
Operators assume that a single policy has identical semantics no matter where it is enforced. In practice the enforcement layer can sit at one of four different interception points, each with its own adapter and failure surface:

1. **Inside the agent process** — via an SDK.
2. **In front of a Model Context Protocol (MCP) server.**
3. **On the network path** — an egress proxy.
4. **In a coding agent's pre-tool hook.**

The gap is that there is no standard way to verify that all four paths produce equivalent decisions, rule verdicts, and audit records under the same policy. A fault in any one adapter can silently diverge from the others.

## Key Contribution
- Identifies the **four interception points** at which an agent-governance policy can be enforced, and frames equivalence across them as a testable property.
- Provides a **differential-testing methodology**: replay a curated set of test cases plus a large generated corpus through every point that can carry a given case, then compare decisions, rule verdicts, and audit records against a reference path (the SDK).
- Measures the **fault-detection power** of the resulting tests using three complementary fault models: injected front-end faults, source-level mutants of the front-end code, and mutants of the policy engines.

## How to Apply This Methodology
The paper's procedure is directly reusable for any multi-point governance deployment:

1. **Pick a reference path.** Treat one interception point (here, the in-process SDK) as the oracle whose decision, rule verdicts, and audit record define correct behavior.
2. **Build a case corpus.** Combine hand-written test cases with a large set of generated cases (the study used 1,360 generated cases on top of the replayed suite).
3. **Replay every case through every point that can carry it.** For each runnable (case, point) pair, capture the decision, the per-rule verdicts, and the audit record.
4. **Compare against the reference.** The study performed 1,865 comparisons per run across points; equivalence is expected wherever a point can carry the case.
5. **Inject faults to validate the tests.** Use (a) injected front-end fault runs (30 here), (b) mutants of the front-end code (149), and (c) mutants of the policy engines (350). A good test suite flags the applicable case-fault pairs.
6. **Distinguish decision-level from record-level detection.** Some faults only show up by comparing the *recorded request*, not the final decision — track both signals separately.

## Results / Findings
- Across all points that could carry a case, decisions, rule verdicts, and audit records **equalled the SDK reference** (1,865 comparisons per run) — except for one real defect the generated cases found: for an integer argument of magnitude **2^53 or greater**, the hook bridge never consulted the PDP. In fail-closed sessions the call was refused with no decision record; in fail-open sessions it was not stopped but merely counted as an evidence gap.
- **Coverage is adapter-limited, not policy-limited.** As the test adapters drive them, 77% of drivable cases cannot be carried by hook mode, and 878 of 1,195 MCP cases reflect adapter configuration rather than gateway behavior.
- The tests flagged all 2,660 applicable case-fault pairs, but **97 of 217 dropped-argument faults** were detected only by comparing the recorded request, not the decision.
- Of the engine mutants that loaded, the two policy engines **disagreed on some case for 66%**, and 25% survived every test case.
- Median decision latency (single laptop): **39.5 ms (SDK), 43.9 ms (hook), 54.7 ms (egress), 91.8 ms (MCP)** — the MCP path is the most expensive.

## Relevance to Our Domain
This is a practical recipe for teams running agent governance at multiple layers (SDK + MCP gateway + egress proxy + coding-agent hooks). It gives a repeatable way to prove policy equivalence across interception points and to find adapter-specific defects — exactly the class of silent divergence that breaks "one policy, many enforcers" assumptions in production agent stacks. It complements the KB's existing notes on agent policy engines, MCP security, and runtime authorization by adding the *verification* step: how to test that your enforcement is actually consistent everywhere.

## References
- Paper: https://arxiv.org/abs/2611.40820
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.40820

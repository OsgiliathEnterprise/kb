---
title: 'Memory Is Not Permission: Guarding Tool Calls Driven by Agent Long-term Memory'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: arXiv (2612.40629)
source_url: https://arxiv.org/abs/2612.40629
date: 2026-12-27
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Memory Is Not Permission: Guarding Tool Calls Driven by Agent Long-term Memory

## Overview

Long-term memory lets an agent reuse information across sessions, but information and authority are not the same thing. The paper introduces **authorization amplification**: a summary, merge, update, or replay can accidentally give a derived memory permission to supply values for sensitive tool arguments that its sources never authorized. ATLAS-Scope addresses this by keeping semantic memory separate from a protected authorization control plane.

## Problem Statement

A memory can be poisoned, stale, or tampered with and still influence an action with external effects. Treating remembered text as permission is unsafe because later transformations can detach a claim from its original purpose, validity interval, provenance, and delegation constraints. The paper therefore asks how to preserve the useful content of memory without allowing it to expand executable authority.

## Key Contribution

- A distinction between facts, authenticated delegations, and argument-level authorization receipts.
- A lifecycle model in which derivation can only narrow authority and revocation propagates through receipt lineage.
- ATLAS-Scope, which mediates sensitive tool arguments before dispatch and rechecks current backend permission.
- A benchmark for authorization amplification across common memory transformations and attacks.

## Technical Approach

The control plane compiles authenticated delegations into receipts containing an authorized scope, evidence, provenance links, validity conditions, and remaining-use budget. A derived claim receives authority bounded by the intersection of its supporting sources; copying receipt-like text does not copy authority. Before a sensitive call executes, the system traces the memories that could influence its arguments, validates the applicable receipts against the current task, and checks the backend's live permission. Facts without a valid receipt remain usable as information but have no executable authority over sensitive arguments.

## Results

The paper reports ten model-dataset panels covering five models, two authorization benchmarks, and the AgentPoison, MINJA, and FragFuse attacks. Across these panels, ATLAS-Scope reports an average unauthorized tool-call success rate of **0.84%** and a benign task success rate of **95.56%**; eight panels report zero unauthorized tool calls. These are the authors' reported measurements, not an independent reproduction.

## Relevance to Our Domain

This note connects agent memory design with runtime authorization. It is relevant to harnesses that summarize or replay memory across sessions: memory content should be useful without becoming a hidden source of privilege. The central design lesson is to enforce authority at the tool boundary rather than relying on the model to recognize malicious instructions.

## References

- Paper: https://arxiv.org/abs/2612.40629
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.40629 (citationCount reported as 0)
- Full text: https://arxiv.org/html/2612.40629

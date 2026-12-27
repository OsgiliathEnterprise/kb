---
title: Authorization-Preserving Context for AI Agents
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: arXiv (2612.40743)
source_url: https://arxiv.org/abs/2612.40743
date: '2026-12-24'
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Authorization-Preserving Context for AI Agents

## Overview
The paper examines how long-horizon agents construct requests from instructions, tool outputs, summaries, checkpoints, and handoffs. Its central claim is that authenticating each source is insufficient: the assembled request can still lose authority, exceed its original scope, become stale, or lose its connection to a later effect. The proposed request-complete protocol carries authorization metadata through the context lifecycle and uses certificates to bind a request, its claim, and its resulting effect.

## Problem Statement
Context compaction and multi-step agent workflows often transform text without preserving the complete authority of the original request. A final provider request may therefore be incomplete, role-elevated, cross-scope, stale, or detached from an effect that was authorized earlier. The paper's threat model assumes complete mediation; it does not attempt to prove that an external network send actually occurred.

## Key Contribution
- Typed context fragments retain source authority, native-role ceilings, scope, purpose, validity, obligations, lineage, and revocation epochs outside lossy natural-language text.
- Proof-carrying transformations preserve the required combination of these properties.
- A current-state gate seals an exhaustively covered request and a uniquely claimable outbox entry; response and effect certificates bind the successful claim to a local committed-state marker.
- Formal semantics address non-amplification, obligation preservation, scope-safe mobility, freshness, and effect confinement.

## Technical Approach
The reference lifecycle is paired with an independent checker and closed-world logical-request adapters for frozen versions of Codex CLI and Gemini CLI. Transformations are checked against explicit capsule relations, while field-removal controls test whether authorization information can be stripped. The evaluation is a logical and static audit rather than a provider-free demonstration of real tool execution.

## Results
- The checker accepts two valid 15-event complete-lifecycle traces and one valid 10-event cross-scope migration trace, and rejects 78 traces derived from 39 mutants.
- A source audit verifies 30 hook anchors, 30 unique source blobs, and 23 fail-closed exclusions.
- An external audit covers 50 license-eligible public Skills with 914 closure entries, 15 COMPINT units, and a deterministic 256-unit GitSkills sample.
- All 963 transformations preserve the six audited capsule relations, and all 4,815 field-removal controls are rejected.

## Relevance to Our Domain
This note is relevant to agent-harness design where context compaction, delegated tools, and long-lived authorization must remain connected. The evidence supports the stated logical boundaries: a unique claim is not a network-send observation, and a committed-state marker is not itself an external effect.

## References
- Paper: https://arxiv.org/abs/2612.40743
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.40743?fields=title,citationCount,year (citationCount 0 at check)

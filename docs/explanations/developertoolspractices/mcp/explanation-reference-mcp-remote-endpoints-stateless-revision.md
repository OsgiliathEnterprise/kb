---
title: 'Remote MCP Endpoints After the Stateless Revision: Compatibility and Protocol-Era
  Transitions'
diataxis: Explanation
domain: developer-tools-practices
topic: mcp
source: 'arXiv: Remote MCP Endpoints After the Stateless Revision: Compatibility and
  Protocol-Era (arXiv:2611.41880)'
source_url: https://arxiv.org/abs/2611.41880
date: 2026-12-01
keywords:
- knowledge-base
- mcp
- developer-tools-practices
- explanations
---
# Remote MCP Endpoints After the Stateless Revision: Compatibility and Protocol-Era Transitions

## Overview
A two-month measurement study of 1,000 remote endpoints on the Official MCP Registry after the stateless revision of 2026-07-28 that removed the initialization handshake. It quantifies which protocol era each endpoint actually serves in response to modern versus legacy requests, and how that mix evolved between October and November 2026.

## Measurement Design
| Parameter | Value |
|-----------|-------|
| Panel | Fixed random panel of 1,000 eligible Official MCP Registry entries |
| Probe dates | 2026-10-24 and 2026-11-24 |
| Probes per endpoint | One modern server/discover request + one legacy `initialize` request |
| Scope limits | No credentials, no tool invocations |
| Evidence classes | legacy-observed-only / dual-era / modern-observed-only / era-unobservable |

## Key Findings
| Metric | Value |
|--------|-------|
| Legacy-observed-only share of era-observable entries (Oct 2026) | 0.797 |
| Legacy-observed-only share of era-observable entries (Nov 2026) | 0.729 |
| Domain-cluster sensitivity interval, Nov entry-weighted share | [0.592, 0.824] |
| Entries legacy-observed-only in Oct and era-observable at both dates | 422 |
| Of those, observed transitions to dual-era evidence | 27 |
| Transitions under a single domain (concentration) | 16 of 27 |
| Transitions beginning with HTTP 401 responses to modern discovery | 17 of 27 |
| Conservative sensitivity analysis: eligible pairs with baseline-observable modern discovery | 386 |
| Newly observed modern-interface transitions in that analysis | 10 |

## Interpretation and Caveats
- The estimates describe **endpoint-response compatibility behavior**, not release provenance — an endpoint may serve both eras internally while only one is observable from the probes.
- Protocol-era visibility is deliberately separated from whether a server *claims* to be post-revision; the study measures what clients actually observe.
- For clients seeking broad reach, the observed prevalence of legacy-only responses supports **retaining a legacy `initialize` fallback** in MCP client stacks.
- A prior preprint (Sunkavalli 2026) probing four weeks after the revision likewise found legacy-observed-only endpoints dominant — consistent with this study's October reading.

## Relevance to Our Domain
Complements our existing note on server-side silent protocol-era downgrades with registry-wide, client-perspective evidence: migration off the `initialize` handshake is slow (a ~7-point drop in legacy-only share over two months), dual-era support remains rare, and a nontrivial fraction of "transitions" are actually authentication walls (HTTP 401) rather than protocol upgrades. Practical inputs for MCP client developers (keep the fallback path) and server maintainers (dual-era serving is the minority pattern in the wild).

## References
- Paper: https://arxiv.org/abs/2611.41880
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.41880
- Data and code (public): https://github.com/zwang-devv/mcp-stateless-migration
- Related KB note: [MCP protocol-era silent downgrade, server-side perspective](explanation-mcp-protocol-era-silent-downgrade-2026-07-28.md)

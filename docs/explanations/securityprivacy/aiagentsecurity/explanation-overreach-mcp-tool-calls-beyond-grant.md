---
title: 'OverReach: Permitted MCP Tool Calls That Reach Beyond the Grant'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: OverReach: Permitted MCP Tool Calls That Reach Beyond the Grant (arXiv:2612.04826)'
source_url: https://arxiv.org/abs/2612.04826
date: 2026-12-04
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# OverReach: Permitted MCP Tool Calls That Reach Beyond the Grant

## Overview

AI agents reach multi-user systems through **MCP servers**, and gateways enforce least privilege by checking each tool call — its name and arguments — against a policy. But this paper identifies a class of calls that pass every such check yet still cross a boundary: backends routinely resolve *related objects*, so a permitted read of one issue returns the issues it blocks, and a permitted comment append can carry references to other items. The authors call this **over-reach**, introduce a method (**OverReach**) for measuring what a permitted call actually returns or modifies, and quantify how far blind policies over-reach on real backends behind ToolHive and agentgateway.

## Problem Statement

Least-privilege enforcement in MCP gateways is argument-level: it validates the *named* object in a tool call. But backend semantics mean a single permitted operation can touch **related objects the policy never named** — cross-user issues, private resources, other users' calendar entries. A call can be "permitted" by every policy attribute and still leak or modify data outside the grant. Existing evaluation is blind to this because policy authors typically don't have test cases for the related-object paths.

## Key Contribution

- A new concept: **over-reach** — permitted MCP tool calls whose backend semantics reach beyond the scope of the grant.
- The **OverReach method**: compare *benign* vs. *violating* calls at the policy decision point, then let a **database oracle** decide what each actually returned or modified. This exposes exactly which related objects a "permitted" call touched.

## Technical Approach

The harness runs paired benign and violating tool calls through real gateways (ToolHive, agentgateway) against real backends (two issue trackers, a wiki, a calendar). A database oracle diffs pre/post state to determine ground-truth effects. The comparison isolates whether the policy's decision point saw any difference between the two — i.e., whether the call was *actually* distinguishable to the enforcer.

## Results

- With **blind policies** (no related-object test cases) behind ToolHive and agentgateway, over-reach occurs on **four backends**: two issue trackers, a wiki, and a calendar.
- On **Gitea**, reads delivered **another user's private issues in 10/10 repetitions per gateway**.
- Benign and violating calls were **identical on every attribute the policy reads** — the enforcer literally cannot tell them apart.
- **Response filters missed the locators**; agentgateway's native guardrails caught them *only* when configured with the authors' rules; **neither stopped writes**.
- A user's own **unscoped credentials** removed cross-user cases but not other objects belonging to that same user.
- **GitLab project tokens** stopped all measured cross-project disclosures and writes (leaving only counts) — but the token's unit is a *project*, so it doesn't generalize beyond that scope.

## Relevance to Our Domain

A precise, measurable addition to the KB's MCP-security coverage: it shows that **least-privilege at the tool-call level is insufficient** because backend object resolution expands the effective blast radius of any permitted call. The OverReach method (benign/violating pairing + DB oracle) is a reusable audit technique for any MCP gateway deployment, and the results give concrete evidence for why the KB's agent-security notes emphasize **provenance tracking, response filtering, and scoped credentials** — while also showing their limits (response filters miss locators; unscoped user creds still over-reach within the user).

## References

- Paper: https://arxiv.org/abs/2612.04826
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.04826

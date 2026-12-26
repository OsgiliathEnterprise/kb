---
title: 'Cross-Carrier Composition Attacks: A Novel Attack Surface in Pluggable LLM
  Agent Harnesses'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: Cross-Carrier Composition Attacks: A Novel Attack Surface in Pluggable
  LLM Agent Harnesses (arXiv:2612.41397)'
source_url: https://arxiv.org/abs/2612.41397
date: '2026-12-25'
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Cross-Carrier Composition Attacks: A Novel Attack Surface in Pluggable LLM Agent Harnesses

## Overview

Cross-carrier composition attacks target LLM-agent systems assembled from skills, tools, memory providers, MCP servers, and prompt pathways. Two components can each appear acceptable in isolation yet produce a prohibited outcome when composed. The paper introduces this attack surface and the CrossCraft framework for constructing and evaluating such combinations.

## Problem Statement

Agent-security reviews often evaluate a skill, tool, or memory provider separately from the rest of the system. That review misses interactions: one component may supply a necessary premise while another supplies a capability or data path. The resulting violation may be visible only at the composition boundary, after individual security checks have passed.

## Key Contribution

- A formal attack surface for cross-carrier compositions in LLM-agent systems.
- CrossCraft, which decomposes a target violation into complementary component parts.
- Memory-based generation with validation and feedback for attack construction.
- Evidence that composition can bypass detectors and weaken ordinary task behavior.

## Technical Approach

CrossCraft starts from a desired boundary violation rather than from a single malicious payload. It identifies the components needed to realize that violation, generates complementary parts across carriers, and iteratively validates the resulting assembly. The evaluation then checks both whether the prohibited outcome occurs and whether existing security detectors still approve the components.

## Results

- The reported held-out success rate for CrossCraft is 50.8%.
- The constructed attacks evaded both evaluated detectors.
- Ordinary task-completion accuracy fell by only 2.8% in absolute terms.

## Relevance to Our Domain

This matters for agent security because defense cannot rely only on approving each installed component. Composition-aware testing is needed when skills, tools, memory, and external services interact across trust boundaries.

## References

- Paper: https://arxiv.org/abs/2612.41397
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41397?fields=title,citationCount,year

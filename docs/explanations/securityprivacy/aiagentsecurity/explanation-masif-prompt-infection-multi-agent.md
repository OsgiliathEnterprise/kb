---
title: 'Beyond a Single Agent: Information-Flow Control Against Prompt Infection in
  Multi-Agent LLM Systems'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: arXiv (2612.37946)
source_url: https://arxiv.org/abs/2612.37946
date: 2026-12-27
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Beyond a Single Agent: Information-Flow Control Against Prompt Infection in Multi-Agent LLM Systems

## Overview

In a multi-agent system, an injected payload can travel through ordinary inter-agent messages and lose its untrusted label at each hop. The paper calls this propagation **prompt infection**. It shows why defenses designed for one agent, such as FIDES or CaMeL, do not automatically remain effective when data crosses several agents.

## Problem Statement

Single-agent information-flow control can stop an attack inside one agent, but a label may be lost when content is passed to another agent. Marking every inter-agent message as untrusted is safer, yet it also prevents legitimate collaboration. The design problem is therefore to preserve provenance across agent boundaries without making all communication useless.

## Key Contribution

- The MASIF architecture extends information-flow control from a single agent to a multi-agent system.
- A global variable store allows untrusted content to be exchanged as opaque references rather than free-form text.
- Global taint tracking and attribute-based access control preserve the trust label across hops.
- Trust-differentiated communication uses schema-enforcing boundaries for untrusted agents.
- Massette, a multi-agent extension of AgentDojo with injection tasks spanning up to four agent boundaries, provides an evaluation setting.

## Technical Approach

Trusted agents can forward opaque references to content held in the global store, while untrusted agents interact through a schema-enforcing boundary. The global taint state and attribute-based policy determine what may be read or forwarded. The intended invariant is that free-form attacker-controlled text cannot enter the privileged context of a trusted agent, independently of the language model being used.

## Results

Across three open-weight models, the paper reports that MASIF reduces attack success to **at most 0.6%**, and to **zero** when an additional per-tool argument rule is applied. The evaluation includes clinical decision-support tasks and injection propagation across multiple agent boundaries. These results are specific to the reported benchmark and models.

## Relevance to Our Domain

MASIF is directly relevant to multi-agent harnesses that share context, memories, or tool outputs. It complements single-agent prompt-injection defenses by treating provenance as a system-level property. The key design question is not whether an agent says it is untrusted, but whether the architecture can preserve that distinction at every communication boundary.

## References

- Paper: https://arxiv.org/abs/2612.37946
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.37946 (citationCount reported as 0)
- Full text: https://arxiv.org/html/2612.37946
- Related evaluation summary: https://agentswatch.dev/daily/2026-12-24/items/masif-information-flow

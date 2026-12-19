---
title: 'SoK: Mapping LLM Agent Guardrails Against Real-World Incidents'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: SoK: Mapping LLM Agent Guardrails Against Real-World Incidents (arXiv:2612.06023)'
source_url: https://arxiv.org/abs/2612.06023
date: 2026-12-04
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# SoK: Mapping LLM Agent Guardrails Against Real-World Incidents

## Overview

A systematization (SoK) that places LLM-agent runtime defenses ("guardrails") and real-world agent incidents on a **shared coordinate grid derived from law**, so that coverage gaps become a computable set difference instead of an ad-hoc comparison. The core result: on an initial corpus, runtime mechanisms decide 27 propositions while real incidents breach 52 — leaving **39 traceable coverage gaps**.

## Problem Statement

Guardrail surveys are usually organized by the threat each mechanism *names*. That framing obscures what each mechanism actually inspects and keeps real-world failures outside the comparison — you can't tell whether a deployed guardrail would have caught an incident that actually happened.

## Key Contribution

- A **law-derived grid**: duties an agent owes its principals under agency law, plus non-waivable interests protected in others under tort, privacy, and computer-misuse law. The grid is generated from explicit rules and written exceptions rather than assembled ad hoc, so missing cells are identifiable systematically and vocabulary choices can be disputed at the rule level.
- A **traceability layer**: every assertion links a mechanism or incident to a grid proposition, attaches a verbatim quote from the primary source, and carries a signature distinguishing human adjudication from a named model release.
- The methodological payoff: mechanisms (what they *decide*) and incidents (what they *breach*) live on the same coordinates, so **coverage = set difference** — any proposition breached by an incident but decided by no runtime mechanism is a traceable gap.

## Results (initial model-pre-labeled corpus)

- Corpus: 25 research releases + 28 first-party incident disclosures; 328 assertions across 68 coded mechanisms, materials, and incidents.
- Runtime mechanisms decide **27** propositions; incidents breach **52**.
- **39 coverage gaps**, concentrated in: final-reply truthfulness, disclosure, task fulfillment, and third-party/user legal interests (property, personal data, unauthorized access, deception).
- Status: preliminary version (17 pages); human adjudication and an interactive corpus release are forthcoming.

## Relevance to Our Domain

This gives the KB's agent-security notes a rigorous way to answer "does our guardrail stack cover incident X?" — by projecting both onto the legal-duty grid rather than matching threat names. The gap concentration (truthfulness, disclosure, task fulfillment) is notable: most deployed runtime defenses inspect tool calls and data flow, but the incidents that actually occur are often about what the agent *says* or fails to do. Cross-link with the prompt-injection taxonomy notes and the agent-oversight-evasion notes — those describe attack mechanics; this SoK provides the coverage accounting.

## References

- Paper: https://arxiv.org/abs/2612.06023
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.06023

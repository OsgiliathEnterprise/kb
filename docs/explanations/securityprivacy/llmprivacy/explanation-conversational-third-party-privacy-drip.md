---
title: 'About Them, Without Them: Third-Party Privacy in Conversational Agents'
diataxis: Explanation
domain: security-privacy
topic: llm-privacy
source: 'arXiv: About Them, Without Them: Third-Party Privacy in Conversational Agents
  (arXiv:2612.37647)'
source_url: https://arxiv.org/abs/2612.37647
date: '2026-12-23'
keywords:
- knowledge-base
- llm-privacy
- security-privacy
- explanations
---
# About Them, Without Them — DRIP

## Overview

Conversational agents built on LLMs often receive messages that reference people who did not submit the request and may not know the interaction took place. The paper calls these people conversational third parties (CTPs) and introduces DRIP to study how and why they are referenced.

## DRIP taxonomy

DRIP categorizes CTP-related messages along four dimensions:

- **Domain:** the social context of the request, such as legal or financial contexts.
- **Referent:** the kind of CTP discussed, such as a named other person.
- **Identifiability:** how readily the CTP can be identified, including direct identifiability.
- **Purpose:** what the agent is asked to do, such as edit or transform material.

A pipeline screens messages for CTPs and annotates them along these dimensions.

## WildChat-4.8M results

Applied to WildChat-4.8M, the pipeline classified 65% of screened messages (200,829 of 308,962) as involving CTPs and found more than 370,000 directly identifiable CTP referent annotations. DRIP subcategories co-varied: how and why CTPs are discussed often depends on the referent type, such as a fictional character versus a named other person.

## Privacy interpretation

The authors examine real WildChat messages from high-co-variation cross-sections and illustrate how targeted harm assessments could be conducted. Their central argument is that evaluation and governance should look beyond the requesting user to people discussed but absent, and that risk is concentrated in particular kinds of CTP references rather than evenly distributed. The reported percentages apply to the screened WildChat subset, not to every conversational interaction.

## References

- https://arxiv.org/abs/2612.37647

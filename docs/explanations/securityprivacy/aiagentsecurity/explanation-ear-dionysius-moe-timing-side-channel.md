---
title: 'The Ear of Dionysius: A Timing Side Channel Between AI Agents That Share a
  Mixture-of-Experts Model'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: The Ear of Dionysius: A Timing Side Channel Between AI Agents That
  Share a Mixture-of-Experts Model (arXiv:2612.41835)'
source_url: https://arxiv.org/abs/2612.41835
date: 2026-12-25
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# The Ear of Dionysius: A Timing Side Channel Between AI Agents That Share a Mixture-of-Experts Model

## Overview
This paper demonstrates that agents with different permissions can leak information through timing when they share a local mixture-of-experts model server. The important insight is that request content can affect how long a serving step takes, creating an observable side channel even without reading another tenant's request directly.

## Problem Statement
A local model server may serve several agents or users with different authorization boundaries. In batch or parallel serving, one request's tokens can influence expert selection and therefore computation time. Another request can observe those timings and infer properties of the other request, undermining isolation between permission domains.

## Key Contribution
- Identifies two timing leaks in December 2026 llama.cpp builds, including an official release.
- Shows that MoE models are necessary for the primary topic leak in the reported tests: models without experts remained at chance.
- Describes a second, finer leak associated with an optional large expert-weight cache.
- Reports that serving one request at a time stopped the topic leak on both tested machines.

## Technical Approach
The author runs local experiments with concurrent requests and timing observations. For the topic test, an observer knows a list of eight possible topics but nothing else about a long reply. The experiment uses Qwen3-30B on two machines, with 48 trials per reported configuration. A second experiment hides one typed word from an eight-candidate set and uses an optional expert-weight cache.

## Results
- The topic of a long reply was identified in 90% of 48 trials on Qwen3-30B and 88% on a second machine; chance is 12.5%.
- Reply language was identified in up to 81% of trials, versus 16.7% chance.
- Models without experts stayed at chance in both topic and language tests.
- With the optional expert cache, the hidden word was selected in 83% of 48 fresh-server runs, compared with a 19% control.
- Serial request serving stopped the topic leak on both machines; the abstract does not claim that this eliminates the second leak.

## Relevance to Our Domain
This is directly relevant to multi-tenant local inference, cross-tenant isolation, and timing side channels. It shows that logical permission separation is insufficient when shared hardware execution exposes content-dependent timing. Reviewers should also distinguish the demonstrated topic leak from the separate expert-cache leak rather than treating serial serving as a complete defense.

## References
- Paper: https://arxiv.org/abs/2612.41835
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41835

## Grounding
Checked on 2026-12-29 against the arXiv abstract page and API record. Experiments were not independently rerun. Citation-impact and related-work lookups were unavailable.

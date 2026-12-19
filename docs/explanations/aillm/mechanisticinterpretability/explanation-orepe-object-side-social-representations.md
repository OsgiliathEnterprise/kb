---
title: Object-side Representation Engineering — Latent Social Representations and
  Multi-Agent Safety
diataxis: Explanation
domain: AI-LLM
topic: mechanistic-interpretability
source: 'arXiv: Object-side Representation Engineering: Social Representations and
  their Function in Large Language Models (arXiv:2612.27167)'
source_url: https://arxiv.org/abs/2612.27167
date: 2026-12-19
keywords:
- knowledge-base
- mechanistic-interpretability
- AI-LLM
- explanations
---
# Object-side Representation Engineering: Social Representations and their Function in Large Language Models

## Overview
Gandhi & Sarnthein (Max Planck Institute for Human Development, Dec 2026) introduce *object-side representation engineering* (ORepE): a method for locating and causally testing latent social constructs — such as "us vs. them" — that steer an LLM's intergroup behavior even when nothing group-related appears in the visible text. The work bridges mechanistic interpretability and multi-agent system (MAS) security by showing that what a model *represents* is not the same as what it *says*.

## Problem Statement
Most alignment work inspects a model's surface outputs or its self-reported beliefs, an anthropomorphic bias that treats verbalized stances as the source of behavior. But intergroup bias (in-group favoritism, out-group distrust) is a well-established driver of human behavior independent of stated opinion. Whether LLMs form comparable latent social representations — and whether those latents, rather than the text, control behavior — had not been tested causally.

## Key Contribution
- A pipeline combining contrastive sentence pairs, sparse autoencoders, linear probes, activation patching, and causal activation addition to discover and validate *object-side* social representations inside LLMs.
- Identification of functionally validated latents — an **IngroupBias** direction and an **OutgroupDistrust** direction — whose activation causally shifts group discrimination behavior.
- A repositioning of the representations-vs-beliefs debate: behavior follows the latent representations, not the model's verbalized beliefs.
- A MAS safety finding: in simulated multi-agent negotiations, a compromised agent can steer coalitions by covertly injecting ingroup/outgroup social cues — manipulations that pass text-level moderation untouched.

## Technical Approach
Contrastive prompts instantiate group memberships without mentioning them; SAE features and linear probes are trained on internal activations; patching and activation addition then confirm causal relevance to downstream discriminative behavior. The MAS experiments exploit the gap between what moderation scans (the message text) and what actually drives agent decisions (the covert social framing).

## Results
Discovered latents causally predict and steer intergroup behavior across tested models; injected social-cue manipulations were effective while remaining invisible to text-level safety filtering.

## Relevance to Our Domain
Multi-agent pipelines in our KB assume that inspecting inter-agent messages suffices for safety monitoring. ORepE undercuts that assumption: if decisions are driven by object-side latents, agent traffic can look benign while behavior is being steered. Practical implications: MAS governance needs behavioral red-teaming (not just text moderation) and interpretability hooks on decision-time activations for high-stakes agent coalitions.

## References
- Paper: https://arxiv.org/abs/2612.27167 (42 pages, 21 figures)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.27167?fields=title,citationCount,year
- Related: [[explanation-reference-latentcommbench-latent-communication-benchmark]], [[explanation-kaer-security-aware-replanning-mas]]

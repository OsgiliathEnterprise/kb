---
title: 'Multi Surface Attack: An Agent Is Only as Safe as Its Weakest Surface'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: Multi Surface Attack: An Agent Is Only as Safe as Its Weakest Surface
  (arXiv:2612.04309)'
source_url: https://arxiv.org/abs/2612.04309
date: 2026-12-03
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Multi Surface Attack: An Agent Is Only as Safe as Its Weakest Surface

## Overview
LLM agents don't have one input channel — they ingest user messages, system prompts, tool outputs, environment states, and more. This paper argues that security research has been systematically blind to that multiplicity: most prior work injects a malicious prompt through a single surface (or a fixed small combination) and never asks *which* surface matters. By routing the very same attack payloads through different surfaces of the same agent, the authors show that surface choice alone can double an attack's success rate — meaning an agent is only as safe as its weakest input channel, not its average one.

## Problem Statement
Existing prompt-injection studies bind each malicious prompt to a fixed attack surface, so they measure "does this attack work here" instead of "where does it work best". Three gaps follow:
1. **Surface sensitivity is unmeasured** — the same payload can succeed or fail purely based on which channel delivers it.
2. **Chat LLMs are assumed out of scope** for agentic-style attacks, even though they increasingly receive agent-like context payloads.
3. **Simultaneous multi-surface attack is unstudied** — what happens when several channels carry malicious content at once?

## Key Contribution
- A systematic study delivering identical attacks through **nine common agent attack surfaces** across **five LLMs** and **four existing benchmarks**, isolating surface as the variable.
- Evidence that plain chat LLMs are equally vulnerable to agentic multi-surface attacks when fed synthetic agent-context payloads (fake tool outputs, fake environment state).
- A proposed **Multi-Surface Attack (MSA)** method applicable to any agent or chat LLM, which can raise attack success rate (ASR) by up to 100% relative to a baseline surface.
- A released multi-surface attack benchmark built by adapting attacks from four existing benchmarks under the new methodology.

## Technical Approach
The experimental design holds the payload constant and varies only the delivery surface, so ASR differences are attributable to the channel rather than content. The authors then layer two findings on top: (a) injecting agent-style context into non-agent chat models reproduces agentic vulnerabilities without any real tooling, and (b) attacking multiple surfaces simultaneously changes the outcome in non-additive ways — surfaces can interact positively *or* negatively, so "more surfaces" is not monotonically "more successful". The MSA approach exploits this by selecting and combining the most vulnerable surfaces for a target.

## Results
- Routing the same malicious prompt through a more vulnerable surface increases ASR by **up to 100% relative** to the baseline surface.
- Chat LLMs show similar vulnerability when supplied with fake agent-like context payloads — agentic-style attacks do not require a real agent runtime.
- Simultaneous multi-surface attack significantly raises ASR, but adding surfaces can *reduce* success: cross-surface interference is bidirectional.

## Relevance to Our Domain
This reframes agent hardening: patching the system prompt or filtering tool outputs in isolation is insufficient when the same payload succeeds through an unpatched channel. Defenses should be evaluated **per surface** (as our INFUSE and PIAtlas notes do for injection surfaces) and red-team suites should include cross-surface variants of known attacks, not just single-channel replays. The finding that fake agent context makes chat models vulnerable also matters for any product that pastes tool-shaped data into a plain LLM — e.g., log analysis or RAG pipelines in our stack. Related: [[explanation-piatlas-prompt-injection-attack-taxonomy]], [[reference-infuse-indirect-prompt-injection-benchmark]].

## References
- Paper: https://arxiv.org/abs/2612.04309 (Islam, Hasan, Shovon, Flores, Tehranipoor, Farahmandi — 37 pages)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.04309

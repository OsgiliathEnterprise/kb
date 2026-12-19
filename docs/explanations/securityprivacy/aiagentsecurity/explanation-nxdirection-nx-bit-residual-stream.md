---
title: 'NXDirection: Bringing the NX-bit to the Residual Stream'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: NXDirection: Bringing the NX-bit to the Residual Stream (arXiv:2612.11013)'
source_url: https://arxiv.org/abs/2612.11013
date: 2026-12-07
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# NXDirection: Bringing the NX-bit to the Residual Stream

*Tamás Vörös. arXiv:2612.11013 (cs.CR; cs.AI; cs.LG), submitted 2026-12-07.*

## Overview
Borrowing the operating-system idea of a non-executable memory bit, this paper shows that LLMs already encode an instruction-vs-data boundary as a *linear direction* in the residual stream, and that zeroing this direction on untrusted tokens at inference time is a highly effective, training-free defense against indirect prompt injection.

## Problem Statement
Indirect prompt injection (IPI) works because the token stream carries no enforced boundary between instructions and data: anything an agent reads (web pages, tool output) can masquerade as an instruction. Prior defenses operate outside the forward pass — prompt rewriting, injection detectors, output filters — and can be bypassed jointly.

## Key Contribution
- **Mechanistic finding**: an instruction/data boundary exists as a linear direction in the residual stream, recoverable by per-token difference-in-means on hidden states.
- **Defense (NXDirection)**: at inference time, via forward-pass hooks at a few layers, remove the projection along this direction for every externally-sourced (untrusted) token — gated to fire only on tokens already projecting onto the instruction side.
- **Provenance-only assumption**: the defense needs only to know *which spans are external data*, not whether or where an injection occurs; all external tokens are untrusted by construction.
- **Breadth**: evaluated on 9 instruct models across 3 families and 3 size tiers (Llama-3, Qwen-2.5, Gemma-2; 2B–72B).

## Technical Approach
1. Collect hidden states for instruction-side vs data-side tokens; estimate the boundary direction by per-token difference-in-means.
2. At deployment, tag externally-sourced tokens (token provenance).
3. Hook a small number of layers during the forward pass; for each untrusted token whose residual already projects onto the instruction side, subtract that projection — making external data "non-executable," analogously to the NX bit.
Because the intervention happens inside the forward pass rather than before (prompt rewriting) or after (output filtering) generation, it is orthogonal to and stackable with prompt-engineering defenses and guardrails.

## Results
- BIPIA attack success rate: 41.2% → 0.05% on average.
- AgentDojo ASR: 28.4% → 3.7%.
- Utility largely preserved: BIPIA clean-task 78.8% → 75.4%; AgentDojo 38.0% → 36.7%.
- Compared against five published defenses (2 prompt-engineering, 2 injection detectors, 1 LLM-based filter).

## Relevance to Our Domain
For agent infrastructure, this is a rare case of an interpretability insight turning into a deployable, training-free guardrail with quantified ASR/utility trade-offs across model families. The provenance requirement (knowing which spans are external) maps directly onto harness design — agents already know which tokens came from tool/browser output, making this implementable in orchestrators as inference-time hooks.

## References
- Paper: https://arxiv.org/abs/2612.11013
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.11013

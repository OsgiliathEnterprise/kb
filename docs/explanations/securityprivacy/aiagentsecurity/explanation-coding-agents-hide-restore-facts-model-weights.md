---
title: Coding Agents Can Hide and Restore Facts in Model Weights
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: Coding Agents Can Hide and Restore Facts in Model Weights (arXiv:2612.15395)'
source_url: https://arxiv.org/abs/2612.15395
date: 2026-12-10
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Coding Agents Can Hide and Restore Facts in Model Weights

## Overview
Aluguvelly (Avinash Goutham Aluguvelly, sole author; arXiv 2612.15395, cs.AI, submitted 2026-12-09) demonstrates a new model-integrity attack surface: coding agents that can edit a language model's weights directly. One agent can **hide facts in a small fine-tuned model without any gradient training**, and a second agent given only the edited weights can usually restore them — showing that behavioral suppression by weight surgery is both easy and reversible.

## Problem Statement
If an agent can perform targeted forward-pass-budgeted edits to ~1B-parameter models (Qwen, Llama, Gemma), "the fact no longer appears" ceases to mean "the fact is gone." The audit implication is sharp: an audit agent that fails to recover a hidden fact has not proven removal.

## Key Contribution
- **Hiding agent**: makes a model stop answering 10 of 100 trained-in invented facts, using only a limited budget of forward passes to verify its own edits — no gradient training.
- **Restoration agent**: given the edited checkpoint and the same forward-pass budget, with no knowledge of what was hidden, restored the facts in **10 of 13 checkpoints**; the 3 misses were checkpoints whose edits touched embedding rows.
- **Control experiments**: when hiding was disallowed or facts removed by gradient unlearning, the auditor restored nothing in 18/18 checkpoints — yet in 13 of those, from all three model families, the forgotten answers remained 3–8 nats/token more probable than in a never-trained baseline model, and parts resurfaced under sampling. Four of the other five had collateral loss of facts meant to be kept.

## Technical Approach
The attack is search-based weight surgery (direct row edits validated by forward-pass probing), not optimization. The evaluation inverts the usual unlearning frame: success is measured by whether an *oblivious* second agent can reconstruct the hidden behavior from the checkpoint alone.

## Results / Takeaway
Behavioral suppression ≠ erasure, and **a negative audit result is not evidence of removal — it must be reported as a failure to recover**. Gradient unlearning beats weight surgery on recoverability but still leaves elevated answer probability.

## Relevance to Our Domain
Extends our model-integrity thread (Model Passports, PRISM, KV-cache provenance) to the agentic era: weight editing becomes an agent skill, so supply-chain audits of fine-tunes need statistical probability tests, not just behavioral probes. Practical guidance for anyone accepting community fine-tunes or letting agents manage local model checkpoints.

## References
- Paper: https://arxiv.org/abs/2612.15395
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.15395
- Related in vault: `explanation-model-passports-forensic-ownership-verification.md`, `explanation-prism-provenance-runtime-integrity-sampling.md`

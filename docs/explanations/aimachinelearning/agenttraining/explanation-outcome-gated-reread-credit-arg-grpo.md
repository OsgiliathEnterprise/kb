---
title: 'Outcome-Gated Reread Credit: Zero-Hyperparameter Token-Level Credit Assignment
  for Grounded RLVR'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-training
source: 'arXiv: Outcome-Gated Reread Credit: Zero-Hyperparameter Token-Level Credit
  Assignment (arXiv:2612.11646)'
source_url: https://arxiv.org/abs/2612.11646
date: 2026-12-07
keywords:
- knowledge-base
- agent-training
- ai-machine-learning
- explanations
---
# Outcome-Gated Reread Credit: Zero-Hyperparameter Token-Level Credit Assignment for Grounded RLVR

## Overview
Asymmetric-Reread-GRPO (ARG) is a token-level credit-assignment rule for group-relative RLVR (GRPO / Dr.GRPO) in **grounded generation** tasks — tool-log reporting, API function calling, retrieval-grounded summarization. Its core observation: in these tasks, most failed rollouts are *mixed* — one unsupported value or a copied distractor row spoils an otherwise accurate answer — yet uniform advantage broadcasting punishes the supported facts and valid syntax along with the error. ARG re-weights only the failure side, at the token level, with zero new hyperparameters and zero new trainable parameters.

## Problem Statement
GRPO-family methods broadcast a single scalar sequence advantage uniformly across every token of a rollout. For grounded tasks this is the wrong granularity: a failed response is typically mostly correct, so a uniform negative update teaches the model to distrust correct values and valid formatting. Prior fixes (reward models, per-token critics, span masking) add parameters, hyperparameters, or variance.

## Key Contribution
- **Outcome-gated asymmetry**: successful rollouts (A > 0), homogeneous groups (A = 0), and parse failures stay exactly uniform. Token-level re-weighting fires **only** on syntactically valid failures inside mixed groups (A &lt; 0).
- **Frozen single-pass reread tagger**: a fixed tagger estimates per-token unsupported probabilities p_it ∈ [0,1] in one pass — zero generated tokens, zero new trainable parameters.
- **Centered, conservative weights**: w_it = 1 + p_it − p̄_i preserves exact mean-one conservation (the group's total advantage is untouched), stays strictly within [1/T_i, 2 − 1/T_i], and is flat-invariant (uniform p ⇒ all weights 1, i.e., it degrades gracefully to plain GRPO).
- **Theory against alternatives**: circular-shift controls inject variance with near-zero signal (−Δ_p/(T_i−1)); value-slot masking yields zero within-value separation; symmetric reweighting doubles cost and adds false-positive variance.
- **Empirics**: across 252 isolated runs and 102,224 verified predictions (Qwen2.5-1.5B/3B, Llama-3.2-3B, unseen-API calling, zero-shot RAGTruth), ARG beats uniform GRPO by **+7.42 pp accuracy** (p_Holm = 0.039) and cuts commission errors **−8.58 pp on 12/12 seeds** (p_Holm = 0.0024), while outperforming Circular-Shift (−11.10 pp), Value-Span-Only (−10.77 pp), and StringMismatch (−13.31 pp) controls — at **1.39% online overhead** with zero training collapses.

## Technical Approach
ARG treats credit assignment as a *gated* post-hoc re-weighting of the failure-only branch of the GRPO update. The reread tagger reads the failed rollout and assigns each token an unsupported probability; centering by the rollout mean (p̄_i) makes the re-weighting advantage-preserving by construction — no tuning knob decides "how much" punishment is redistributed, which is why the method is hyperparameter-free.

## Relevance to Our Domain
A rare result in our RLVR/GRPO coverage that is both theoretically clean (conservation + bounds + flat invariance) and statistically validated per-seed. For any agent fine-tuning on tool calls or RAG outputs — where hallucinated values, not style, are the dominant failure — ARG is the drop-in alternative to uniform advantage broadcasting worth trying first; contrast with our optimistic-verifiers/reward-hacking and RLVR-trace-reliability notes.

## References
- Paper: https://arxiv.org/abs/2612.11646
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.11646

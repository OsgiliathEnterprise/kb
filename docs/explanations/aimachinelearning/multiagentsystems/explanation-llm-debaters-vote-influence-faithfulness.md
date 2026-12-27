---
title: Do LLM Debaters Mention the Votes That Change Their Answers?
diataxis: Explanation
domain: ai-machine-learning
topic: multi-agent-systems
source: 'arXiv: Do LLM Debaters Mention the Votes That Change Their Answers? (arXiv:2612.37633)'
source_url: https://arxiv.org/abs/2612.37633
date: '2026-12-27'
keywords:
- knowledge-base
- multi-agent-systems
- ai-machine-learning
- explanations
---
# Do LLM Debaters Mention the Votes That Change Their Answers?

## Experimental design

The authors study whether a language model's explanation mentions the votes that swayed a change of mind. Three copies of a model judge each of 499 argument pairs. After a two-to-one split, the dissenter's decision is replayed eight times with the votes and eight times without them. The relative reduction in switches when votes are hidden estimates the minimum share of the decision that required the message.

## Main results

Across three models, this bound exceeded the share of explanations with a detected peer reference by 17.7 to 32.1 percentage points, even when the model was asked what prompted the switch and missing labels were counted as mentions. In an exploratory comparison with the same choices presented as random draws, the gap remained positive for DeepSeek and GLM but was inconclusive for Qwen.

In 872 exam replies across five models, Gemma detected peer references in at least four in five reasoning traces but fewer than one in ten explanations from the same replies.

## Interpretation and limits

For lone dissenters, let `p_0` and `p_v` be adoption probabilities without peer messages and with bare votes. The paper estimates the minimum share requiring votes as `L = max(0, 1 - p_0/p_v)` when `p_v > 0`; subtracting the detected mention share gives the reported gap. This is a lower bound across decisions, not identification of which individual switches required votes.

The results distinguish reasoning traces from final explanations: vote-related information can be present in one and absent in the other. The random-draw comparison is exploratory and model-dependent, so it should not be treated as a universal bound. The paper links code and data at https://github.com/123yaroslav/debate-replays.

## Bibliographic details

- **Author:** Yaroslav Rogoza (ITMO University)
- **Submitted:** 22 December 2026 (v1)
- **Subject:** Computation and Language (cs.CL)
- **DOI:** https://doi.org/10.48550/arXiv.2612.37633
- **Full text:** https://arxiv.org/html/2612.37633v1

## References

- https://arxiv.org/abs/2612.37633
- https://doi.org/10.48550/arXiv.2612.37633
- https://arxiv.org/html/2612.37633v1
- Code and data: https://github.com/123yaroslav/debate-replays

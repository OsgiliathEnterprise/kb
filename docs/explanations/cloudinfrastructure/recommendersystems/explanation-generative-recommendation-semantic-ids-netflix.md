---
title: 'Generative Recommendation at Netflix with Semantic IDs: Autoregressive Beam
  Search vs. Multi-Token Prediction'
diataxis: Explanation
domain: cloud-infrastructure
topic: recommender-systems
source: Netflix TechBlog
source_url: https://netflixtechblog.com/generative-recommendation-at-netflix-with-semantic-ids-8626c8d802f4
date: 2026-12-19
keywords:
- knowledge-base
- recommender-systems
- cloud-infrastructure
- explanations
---
# Generative Recommendation at Netflix with Semantic IDs

Netflix explores using an LLM (Qwen3-8B backbone) as a **unified recommender and content-Q&A model**. The bridge between language understanding and catalog entries is the **Semantic ID (SID)**: a short sequence of learned codes derived from content embeddings, instead of an opaque catalog lookup key. This note explains the architecture and the central engineering trade-off Netflix measured — generating SID tokens one at a time (autoregressive + beam search) versus all at once (multi-token prediction, MTP). See the companion diagram [generative-recommendation-sid-autoregressive-vs-mtp.excalidraw](generative-recommendation-sid-autoregressive-vs-mtp.svg).

## What a Semantic ID is and why it solves cold start

- A conventional catalog ID carries no semantics: the model cannot relate two titles through the ID itself.
- An SID is a **4-token sequence of learned codes** (from content embeddings, not genre labels). Early codes capture broad similarity, later codes refine it — two related thrillers share a prefix.
- **Cold start**: a brand-new title gets an SID from its content alone, so it inherits a connection to titles the model already knows via prefix similarity — no viewing history required. In the full-system comparison this yielded the largest gain: **+77.3% ranking accuracy on new titles** vs. the previous non-SID model.

## Unified model design

- SID tokens are added to the LLM vocabulary; training mixes recommendation examples, content questions (generated from title metadata), and general instructions.
- For a recommendation request the model reads member history + context and **generates the SID of a relevant title**. Content questions produce hybrid answers of text and SIDs.
- Crucially, recommendation reuses the **standard text-generation output layer**, replacing the previous catalog-sized ranking head (auxiliary retrieval layer). Evaluation stays separate for recommendation, content QA, and general language quality.

## The two generation strategies

| | Autoregressive (one SID token at a time) | Multi-Token Prediction (MTP) |
|---|---|---|
| Mechanism | Predict token 1, condition token 2 on token 1, …; beam search keeps multiple candidate prefixes | Separate output heads predict all 4 codes **in parallel** from a shared context |
| Dependencies | Each code conditioned on the prefix — valid complete SIDs | Codes predicted independently — individually plausible codes can form a poor complete SID |
| Quality (8B model, relative) | **+2.0% overall ranking, +7.3% discovery ranking**, +2.0% content QA | Baseline |
| Training cost | **62% lower** | Baseline |
| Serving throughput | Baseline | **~75% more requests/second** |
| New-title ranking | −0.8% | Slight advantage |

Enhancements on each side:
- **Autoregressive + constrained decoding**: every beam step is restricted to valid SIDs of the eligible catalog for that request, so the model cannot emit an unresolvable SID; member-history computation is shared across beam candidates.
- **MTP + ranking objective**: an added training objective rewards ranking the correct title above alternatives by scoring the *complete* SID, helping the parallel heads cooperate.

## Decision rule

Netflix chose **autoregressive generation as the default** (better quality, cheaper training). MTP stays relevant when **serving throughput is the priority** or when an application needs scores for **every** title in the catalog (scoring-all is awkward with beam search).

## Secondary findings worth remembering

1. **Capability regression after vocabulary expansion**: after fine-tuning with the expanded SID vocabulary the model scored *worse* than the non-SID baseline on instruction-following and general knowledge. A dedicated **RL stage** recovered it (e.g., IFEval +12.8%). Adding domain tokens to an LLM is not free for general capability.
2. **Task transfer is not guaranteed**: training on content questions substantially improved content QA while leaving ranking nearly unchanged — motivating staged training (continual pre-training for content, SFT for recommending).
3. **Training systems matter**: example packing (less padding waste), memory-efficient training over the large SID vocabulary, and better distributed training state gave **2.8× faster training at 73% lower cost** vs. the non-SID baseline.
4. Offline setup: Qwen3-8B open-weight backbone; nMRR as the ranking metric; LLM-judge for content QA; a smaller model reproduced the autoregressive-favors-quality conclusion.

## Open problems

Unfamiliar SID patterns (titles unlike anything in training) may still need extra content in the prompt or a model update; online experiments, SID-length tuning, task-mixture tuning, and phrasing robustness are the stated next steps.

## References

- Netflix TechBlog original: [Generative Recommendation at Netflix with Semantic IDs](https://netflixtechblog.com/generative-recommendation-at-netflix-with-semantic-ids-8626c8d802f4)
- Underlying paper: Oh et al., 2026, *Personalized LLM Recommendation with Semantic IDs: Autoregressive Beam Search vs. Multi-Token Prediction*, [arXiv:2610.15864](https://arxiv.org/abs/2610.15864)
- TIGER / generative retrieval: Rajput et al., *Recommender Systems with Generative Retrieval*, [NeurIPS 2023](https://proceedings.neurips.cc/paper_files/paper/2023/hash/20dcab0f14046a5c4b5913a44bb0fce0-Abstract-Conference.html)
- Multi-token prediction: Gloeckle et al., *Better & Faster Large Language Models via Multi-token Prediction*, [ICML 2024](https://proceedings.mlr.press/v235/gloeckle24a.html)
- Related in this KB: [OPERA one-pass ranking & allocation](explanation-reference-opera-one-pass-ranking-allocation.md)

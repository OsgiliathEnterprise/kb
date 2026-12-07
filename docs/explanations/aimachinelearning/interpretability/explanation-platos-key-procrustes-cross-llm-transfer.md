---
title: 'Plato''s Key: Closed-Form Procrustes Rotations Make One LLM Use Another''s
  Representations'
diataxis: Explanation
domain: ai-machine-learning
topic: interpretability
source: HackerNews
source_url: https://hazyresearch.stanford.edu/blog/2026-11-25-platos-key
date: 2026-12-06
keywords:
- knowledge-base
- interpretability
- ai-machine-learning
- explanations
---
# Plato's Key: Closed-Form Procrustes Rotations Make One LLM Use Another's Representations

Hazy Research (Stanford, Cheng/Liu/Yau/Ré, 25 Nov 2026) asks whether the **Platonic
Representation Hypothesis** (PRH) holds in its strongest form: not just that separately trained
models learn *geometrically similar* representations, but that **one LLM can use another's
representations in place of its own, with no gradient descent**. Answer: yes — and the map is a
**rotation plus one global scale, fit in closed form**.

![Extract → map → swap pipeline and headline findings](platos-key-procrustes-transfer.svg)

## The experiment: key-value swap across frozen LLMs

Factual recall behaves like a **key–value lookup**: early-to-middle layers build a *key* at the
last subject token, later layers retrieve the *value* from MLP weights. The test: a recipient
asked "The capital of Germany is" answers "Berlin". Take a donor LLM's hidden state at "France",
map it into the recipient's space, and **swap it in at the recipient's "Germany" token**. If the
recipient answers "Paris", the representation has functionally transferred.

The map (fit on **&lt;5,000 shared training facts**, thin SVD, closed form):

```
ẑ_B = μ_B + s·R·(z_A − μ_A)
R   = U Vᵀ   where  Z̃_B Z̃_Aᵀ = U Σ Vᵀ        (orthogonal Procrustes)
s   = √( ‖Z̃_A‖_F / ‖Z̃_B‖_F )                  (one global scale)
```

Setup: **12 base LLMs, 8 families, 1.5B–27B params** (Llama-3.1-8B, Llama-3.2-3B, Mistral-7B,
Falcon3-7B, Granite-3.1-2B, DeepSeek-7B, GLM-4-9B, Qwen2.5-1.5B/7B/14B, Gemma-2-9B/27B);
**20 model pairs, 8,800 facts, 16 relations** (capitals, authors, …); swap layers (ℓ_A, ℓ_B)
selected by validation transfer accuracy.

## The four load-bearing numbers

1. **Median transfer accuracy 41%** (range 34–46%) vs **55% self-swap** (swapping in the
   recipient's *own* "France" key) — the rotation retains a median **73% of self-swap accuracy**
   (60–93%), and cross-family retention (75%) ≈ within-family (69%). Family boundaries barely
   matter.
2. **Simpler is not worse**: ridge regression (unrescaled), whitened rotation (vecmap), and a
   trained MLP significantly beat the rotation in **only 7%** of Holm-corrected comparisons.
   Rescaling rescues ridge; a least-squares scale *hurts* — preserving the recipient's own
   activation spread matters more than optimal fitting. Even unpaired **Wasserstein Procrustes**
   reaches 87% of the rotation's accuracy.
3. **Geometric similarity ≠ functional interchangeability.** Selecting swap layers by
   **mKNN similarity (the PRH paper's own metric) yields median 4.5%** — a tenth of transfer-
   accuracy-based selection. mKNN peaks in the first 5% of recipient depth; functional transfer
   peaks at **22–38% of depth**. Aligning "similar" layers is the wrong objective.
4. **Chaining and compression imply a shared latent space.** Composed rotations A→B→C retain a
   median **99%** of direct A→C accuracy (40/47 chains ≥95%, none &lt;92%); a rotation fit on the
   top **256 principal components retains 74%** (87% at 512, 4% at 16) despite original widths of
   1,536–5,120. Consistent with all LLMs being **rotated views of one lower-dimensional space**.

## Dark memories: the strongest practical claim

Of 2,600 facts the donor recalls but the recipient fails to, **56% qualify as dark memories** —
stored but unretrievable (pass at least one of: 3-shot in-context, paraphrase, top-1 of ≤50
same-relation candidates). Swapping in the donor's rotated key **recovers 18% of them (267/1,463)
with zero weight updates**; no control exceeds 1.1%. Consequence: some recall failures are *key
failures, not knowledge gaps* — the answer is in the MLP weights, addressable only by a better
query vector.

## Why it matters / applications

- **Functional evidence for PRH** — beyond CKA/mKNN similarity metrics, which the paper shows are
  poor predictors of interchangeability.
- **Knowledge porting without retraining**: fit a rotation per model pair (or, per the compression
  results, one rotation per model into a shared canonical space).
- **Latent communication ("Neuralese")**: senders can emit hidden states the receiver decodes in
  its own space; also cheaper inference by reusing another model's hidden states.
- Fits the lab's "MLPs as Hebbian associative memories" view: one model's rotated keys query
  another's memory.
- **Caveats**: factual-recall task only, base (non-post-trained) models, 1.5B–27B scale, swap
  layers hand-selected per pair; the 41% ceiling means it is a research probe, not yet a feature.

## Related notes

- [Train Once, Transfer Where? Probe Transfer Across Models](explanation-train-once-transfer-where-probe-transfer.md) — same Procrustes machinery on probes; alignment ≠ transfer here too
- [Neuron Community Discovery](explanation-neuron-community-discovery-sparse-behaviors.md)

## References

- [Plato's Key — Hazy Research, Stanford (25 Nov 2026)](https://hazyresearch.stanford.edu/blog/2026-11-25-platos-key)
- [The Platonic Representation Hypothesis (arXiv 2405.07987)](https://arxiv.org/abs/2405.07987)
- [Orthonormal mapping of cross-model representations (vecmap, whitened rotation)](https://github.com/artetxem/vecmap)
- [Wasserstein Procrustes (arXiv 1805.11222)](https://arxiv.org/abs/1805.11222)

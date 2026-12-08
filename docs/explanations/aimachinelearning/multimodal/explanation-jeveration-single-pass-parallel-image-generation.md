---
title: 'Jeveration: One-Forward-Pass Image Generation from a Frozen VLM via Joint
  Decisions'
diataxis: Explanation
domain: ai-machine-learning
topic: multimodal
source: HackerNews
source_url: https://carol-lyh.github.io/Jeveration/
date: '2026-12-08'
keywords:
- knowledge-base
- multimodal
- ai-machine-learning
- explanations
---
# Jeveration: One-Forward-Pass Image Generation from a Frozen VLM via Joint Decisions

**Paper:** Liu, Li, Zhang, Wang — *Jeveration: System One Models Now Generate*, arXiv:2611.24738 (v2, 2026-11-20).

## The core idea in one paragraph

Autoregressive models generate images token-by-token; diffusion models denoise iteratively. Jeveration removes sequential sampling entirely: it asks a **frozen Qwen3.5-4B VLM** for **one typed decision** in which **all 128 discrete image codes are chosen in parallel** in a **single forward pass** — 78 ms for a 512×512 image end-to-end on one H200 (decoding included), 122× faster than Janus-Pro-7B, at 0.74 GenEval. Only LoRA adapters and output heads are trained; the backbone stays frozen. One checkpoint also covers image-to-image generation and dense prediction (segmentation, depth, surface normals).

## Why parallel prediction normally fails: the total correlation gap

If each of the N code positions samples independently, `q_ind(c|y) = ∏ q_i(c_i|y)`, the best forward-KL approximation to the true image distribution leaves a gap equal to the **total correlation** `Σ H(c_i|y) − H(c|y)` — the measure of how strongly codes depend on each other. A coherent image *requires* that dependence; an independent model matches only marginals, so different regions "follow different images" and do not fit together.

**The fix: a shared random state.** Jeveration draws one random state sequence `ξ` per image and conditions *every* position on it:

```
q_θ(c|y) = E_{ξ~p0} [ ∏_i q_{θ,i}(c_i | y, ξ) ]
```

Codes are still sampled independently *given* `(y, ξ)`, but the shared dependence on `ξ` captures cross-position dependency — each draw of `ξ` yields a different but globally coherent image.

## Architecture

![Jeveration architecture](diagram-jeveration-frozen-vlm-one-pass.svg)

- **Backbone:** frozen Qwen3.5-4B with **shared LoRA adapters**; input prefix causal, decision tokens attend bidirectionally in full-attention layers.
- **Image tokenizer:** frozen **TA-TiTok**, N = 128 codes per image; decoder fine-tuned for 512-px output and prompt-conditioned.
- **Decision tokens:** initialized from the random state `ξ` (position mask probability ρ = 0.6, uniform random codes elsewhere, Gaussian noise σ = 0.1 — following Di[M]O). For dense prediction the same tokens act as spatial queries aligned with visual tokens.
- **Image head:** two branches sum logits — a **codebook branch** (classifier initialized from the tokenizer codebook) and a **wide branch** (initialized at zero, free logits). Ablation: both together (GenEval 0.64) beat wide-only (0.60) and codebook-only (0.59).
- **Task heads:** segmentation classes / depth / normals regression per query.

## Two-phase training (why direct supervision is not enough)

Trained on target images alone, the model **ignores ξ** (it is sampled independently of the target). Hence:

1. **Phase 1 — learn the image distribution:** train the architecture as a masked model (VLM frozen) filling masked image codes from visible codes, teaching inter-code dependence.
2. **Phase 2 — learn to decide:** the decision model starts from phase 1, turns random states into whole images in one pass, and is guided by a Di[M]O-style distribution-matching loss: a frozen phase-1 model `φ` and an auxiliary model `ψ` (tracking θ) re-predict masked codes of θ's samples; θ updates on `sg(p_ψ − p_φ)ᵀ ℓ_θ`. The two agree only when the codes fit together, forcing θ to coordinate through ξ. A correction target (low-confidence positions completed by the frozen model) refines details late in phase 2.

All guidance models are **training-only** — inference remains one forward pass of θ.

## Results that matter

| Task | Metric | Result |
| --- | --- | --- |
| Text-to-image 512 px | latency / GenEval | 77.8 ms on 1× H200 (fastest compared), 0.74 |
| vs. Janus-Pro-7B / 1B | speedup | 122× / 98× |
| Image-to-image | structure fidelity | HED 0.880, depth δ1 0.802, colorize 0.937 (91.7 ms/pass) |
| NYUv2 dense | mIoU / depth abs / normals | 67.7 / 0.267 m / 24.2° — on par with dense-only models (67.8), +14.2 mIoU over DeepLabV3+ |

Ablations: fixing ξ instead of randomizing drops HPSv2.1 28.27→26.63; joint training on all three tasks costs almost no text-to-image quality (GenEval 0.74 vs 0.73).

## Why it matters (Systems-1 framing)

Kahneman-style: "System 1" models (fast, parallel, intuitive) previously could only *decide*, while generation required "System 2" iteration (tokens, denoising steps). Jeveration shows a decision paradigm can also **generate** holistically — collapsing the latency floor for unified visual models and showing a frozen VLM's visual-semantic knowledge is reusable for generation with only adapters + heads. Watch-outs: quality still trails top one-step diffusion at 1024 px (e.g. Z-Image-Turbo 0.76 GenEval), and normals quality degrades from cross-task capacity sharing.

## References

- Project page: [Jeveration: System One Models Now Generate](https://carol-lyh.github.io/Jeveration/)
- arXiv paper: [arXiv:2611.24738 — Jeveration: System One Models Now Generate](https://arxiv.org/abs/2611.24738)
- Code: [GitHub Carol-lyh/Jeveration](https://github.com/Carol-lyh/Jeveration)
- HackerNews frontpage listing via RSS feed

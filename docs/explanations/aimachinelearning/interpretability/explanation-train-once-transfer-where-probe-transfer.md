---
title: Train Once, Transfer Where? Better Alignment Does Not Mean Better Probe Transfer
diataxis: Explanation
domain: ai-machine-learning
topic: interpretability
source: 'arXiv: Train Once, Transfer Where? Better Alignment Does Not Mean Better
  Probe Transfer (arXiv:2611.41870)'
source_url: https://arxiv.org/abs/2611.41870
date: 2026-11-30
keywords:
- knowledge-base
- interpretability
- ai-machine-learning
- explanations
---
# Train Once, Transfer Where? Better Alignment Does Not Mean Better Probe Transfer

*Engin Deniz Alpman, Hüseyin Oktay Altun. arXiv:2611.41870 (cs.LG; cs.CL; cs.CR), submitted 2026-11-30. 16 pages; project page and verified-metrics code released.*

## Overview
Linear probes on LLM activations are cheap monitors for safety, truthfulness, and prompt injection — but they normally must be retrained whenever the underlying model changes. This paper asks whether a read-only probe trained on one model can *transfer* to another using only unlabeled text. Across 30 model pairs from four families, Procrustes-aligned probes retain 95–99% of native above-chance AUROC on input-property tasks — but the surprising finding is that *better alignment does not mean better transfer*: more sophisticated aligners (Ridge, Kernel Ridge, MLPs) beat Scaled Procrustes in fit quality yet lose in actual probe transfer.

## Problem Statement
Safety monitors built as linear probes over activations are cheap and effective, but they're model-specific: swap the base model (new version, different family) and the probe is stale until you can label data for the new model. The natural fix — aligning activation spaces between models so a probe carries over — has a hidden assumption: that the best geometric alignment of activations is also the best alignment *for probe transfer*. This paper tests that assumption head-on.

## Key Contribution
- **Transfer works well on input-property tasks**: probes mapped via a 600-sentence SQuAD Orthogonal Procrustes rotation retain **95–99%** of matched native above-chance AUROC across six models from four families (Qwen, Gemma, Llama 3.1, OLMo 3; 30 directed pairs) on hh-rlhf, XSTest, and MATH-500 — at zero extra VRAM (the probe folds into a single dot product).
- **Transfer degrades exactly where it matters most for safety**: behavioral sycophancy (counter-bias drops reflect label disagreement), 4K indirect prompt injection, and adaptive evasion.
- **Counterintuitive main result**: better alignment ≠ better transfer. Whitened rotations hurt transfer at N=600; Ridge, Kernel Ridge, and MLP aligners beat even Scaled Procrustes in R² and cosine similarity yet trail it in transfer at every calibration size up to 20,000 sentences.
- **Simple wins**: a zero-hyperparameter mean-shift (difference-of-means) probe transferred best on all four mechanism tasks and matched or beat source-CV L2 logistic regression.
- Multi-source averaging closes 38–46% of remaining non-ceiling gaps without target labels; held-out in-domain XSTest calibration yields **4.8% false alarms at 82% unsafe recall**.

## Technical Approach
The study maps probes from a source model's activation space to a target's by learning an alignment (Procrustes rotation, ridge variants, kernel methods, MLPs) on N unlabeled sentences, then evaluating the transported probe against native probes trained directly on the target. The key analytical insight is that alignment objectives (minimizing representation distance in R²/cosine) optimize for *representation similarity*, while probe transfer needs preservation of the specific low-dimensional directions the probe reads — extra representational fidelity can actively rotate or blur those directions. The difference-of-means probe succeeds precisely because it only needs to preserve two class centroids, the minimal structure a linear monitor requires.

## Results
- 95–99% above-chance AUROC retention on input-property tasks with just 600 unlabeled sentences for alignment.
- Failure modes are behavioral/adaptive: sycophancy, indirect injection at 4K context, adaptive evasion — the categories where a stale monitor is most dangerous.
- Practical operating point demonstrated: 4.8% false alarms at 82% unsafe recall on XSTest with in-domain calibration only.

## Relevance to Our Domain
This gives interpretability practitioners a concrete recipe for keeping safety monitors alive across model upgrades: Procrustes-align (or even just mean-shift) the probe instead of retraining, budget ~600 unlabeled target sentences, and expect full fidelity on input-property checks but *degraded* detection of behavioral and adaptive attacks — which still need native evaluation. The "better alignment ≠ better transfer" result is a general warning for any representation-alignment pipeline (continual learning, cross-model distillation): optimize the downstream functional objective, not geometric similarity.

## References
- Paper: https://arxiv.org/abs/2611.41870
- Project page: https://runelab.ai/research/linear-probe-transfer
- Code & verified metrics: https://github.com/RuneLabAI/linear-probe-transfer
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.41870

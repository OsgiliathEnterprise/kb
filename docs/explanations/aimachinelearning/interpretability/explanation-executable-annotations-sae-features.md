---
title: Executable Annotations for Sparse Autoencoder Features
diataxis: Explanation
domain: ai-machine-learning
topic: interpretability
source: 'arXiv: Executable annotations of SAE features (arXiv:2612.29416)'
source_url: https://arxiv.org/abs/2612.29416
date: 2026-12-18
keywords:
- knowledge-base
- interpretability
- ai-machine-learning
- explanations
---
# Executable SAE Feature Annotations — Descriptions You Can Test, Not Just Read

*Corrigé et enrichi par KB Zookeeper le 2026-12-19 : la version initiale décrivait à tort une pipeline multi-agents LLM. La méthode réelle du papier (arXiv:2612.29416, Aditya N. Singh, v1 du 17 déc. 2026, accepté à ICLR 2027) est déterministe et **sans LLM** — vérifiée contre l'abstract arXiv.*

## Overview

Sparse autoencoder (SAE) features are used in practice through their natural-language descriptions — but those descriptions are systematically wrong at deployment scale. Features fire at a prevalence of ~10⁻⁴, while LLM-generated descriptions are evaluated on **balanced** accuracy (prevalence-independent). Rescored at natural prevalence, LLM descriptions collapse to **0.01–0.05 F1** and describe concepts that are **40–200× more prevalent** than the actual feature.

The paper's key reframing: annotating a feature is equivalent to **learning a Boolean function over the one-hot encoding of a token and its context**. An "executable annotation" is therefore that function — a per-token detector you can run on held-out text, not prose you read.

## Key Contribution

- Formal reduction: feature annotation = Boolean function learning over (offset, token) literals.
- Concrete instantiation: a **monotone linear threshold function (LTF)** over (offset, token) literals, learned per feature and evaluated directly as a per-token detector on held-out text.
- **No LLM in the pipeline** — annotations are learned and evaluated mechanically, which removes LLM plausibility bias from the loop entirely.
- Scale: **147k features across three GemmaScope dictionaries** annotated and evaluated in **7 hours on one quad-GH200 node**.

## Results

- LTF annotations outscore LLM descriptions on the field's own (balanced) benchmarks, and score **~5–24× higher at natural prevalence**.
- At natural-prevalence scale, a dictionary resolves into **strata that balanced evaluation cannot distinguish** — balanced accuracy hides which features are actually usable.
- The learned LTF weights are interpretable in themselves: they expose multilingual concepts, boilerplate templates, and superposition directly.
- **Zero-shot transfer to a protein language model**: the same method, unmodified, recovers established structural motifs (zinc-finger spacing, Kelch repeats, P-loop motifs) from sequence-only representations — evidence the approach generalizes beyond text LLMs.

## Relevance to Our Domain

Upgrades the KB's interpretability line from "read the label" to "run the test": any SAE-based monitoring or steering pipeline we build should require prevalence-aware, executable feature descriptions (e.g., LTF detectors) before trusting them for audit or safety decisions. Balanced-accuracy leaderboard numbers on SAE descriptions are misleading at deployment prevalence of 10⁻⁴.

## Practical Notes

- Code and annotations: https://github.com/ansingh1214/feature-dissection
- Accepted at ICLR 2027; cs.LG / cs.AI / cs.CL; licence CC BY 4.0.
- Monotone LTF choice keeps annotations simple, auditable, and fast — the whole GemmaScope-scale annotation run fits on a single 4-GPU node.

## References

- Paper: https://arxiv.org/abs/2612.29416
- Code: https://github.com/ansingh1214/feature-dissection
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.29416
- Related: explanation-llm-jailbreak-introspection-latent-space.md, explanation-abliterated-model-backdoor-credential-exfiltration.md

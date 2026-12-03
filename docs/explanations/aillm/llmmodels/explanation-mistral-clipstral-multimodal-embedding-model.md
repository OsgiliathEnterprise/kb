---
title: 'Mistral Clipstral: A 1.24B Open-Weight Multimodal Embedding Model for Text,
  Image, and Video Search'
diataxis: Explanation
domain: AI-LLM
topic: LLM-Models
source: Developpez
source_url: https://intelligence-artificielle.developpez.com/actu/389695/La-societe-francaise-d-IA-Mistral-lance-Clipstral-un-modele-a-poids-ouvert-pour-la-recherche-d-images-et-de-videos-1-24-milliard-de-parametres-sur-un-seul-GPU-et-gratuit-sous-licence-Apache-2-0/
date: 2026-12-02
keywords:
- knowledge-base
- LLM-Models
- AI-LLM
- explanations
---
# Mistral Clipstral: A 1.24B Open-Weight Multimodal Embedding Model for Text, Image, and Video Search

Mistral AI launched **Clipstral** (internally "Mistral Multimodal Embed") in early December 2026: an open-weight embedding model that maps **text, images, and video into a single shared vector space**, so one index can serve semantic search across all three content types. Weights and inference code are on Hugging Face ([mistralai/Mistral-Multimodal-Embed-1B](https://huggingface.co/mistralai/Mistral-Multimodal-Embed-1B)) under **Apache 2.0** — commercial use included — alongside a technical report, a Gradio demo, and example Jupyter notebooks.

## What an embedding model is (and is not)

Unlike a chatbot, an embedding model generates nothing: it transforms whatever you feed it into a vector — the digital fingerprint that underpins semantic search, recommendation systems, and retrieval-augmented generation. The interesting property of Clipstral is that all three modalities land in the *same* space, enabling bidirectional visual search (image → matching text, text → matching image/video) without separate per-modality models or cross-modal alignment glue.

## Specs at a glance

| Property | Value |
| --- | --- |
| Parameters | ~1.24B (repo tagged 1B class) |
| Modalities | Text (dozens of languages), images at native resolution, video as 16-frame clips |
| License | Apache 2.0 (free commercial use) |
| Hardware | Runs on a single Nvidia H100 or H200 GPU |
| Availability | Hugging Face: weights + inference code + technical report + Gradio demo |
| Fine-tuning | Via Mistral's Forge platform (no hosted API/pricing announced at launch) |

The "compact" framing is the whole pitch: one small model that does everything adequately, instead of several specialized models each dominating a category. At 1.24B parameters it fits on a single H100/H200, which is what lets companies run it **on their own hardware next to private data** — no API round-trip for sensitive corpora.

## Benchmarks (Mistral's own evaluation vs 14 open competitors, 37 criteria)

| Capability | Result |
| --- | --- |
| Image retrieval | **80.2%**, top of its size class (Qwen3 encoder: 77.5%) |
| Multilingual retrieval (XM3600, 36 languages) | **59.7 R@1** all languages; non-English performance comparable to English — several English-focused reference models fall below 15 R@1 in other languages |
| Resolution robustness | Constant accuracy from 224 px to 1036 px (vision transformer processes images at native size/format); leads image *and* video retrieval at every tested resolution |
| Speed/accuracy tradeoff | On one H200 (bfloat16, torch.compile, 448 px protocol), no competitor is both faster and more accurate in any of the four task groups |

Mistral's report is unusually candid about weaknesses: Meta's larger PE-Core-G still leads image *classification*, Qwen models lead video classification, and for English-only retrieval Clipstral sits just behind smaller rivals. The selling point is breadth in one compact model, not category dominance.

## Practical use cases highlighted by Mistral

1. **Bidirectional visual search** — query an image database with text or vice versa.
2. **Zero-shot classification** — natural-language descriptions replace training labels entirely.
3. **Large-scale data cleaning** — detect near-duplicates, flag inconsistent captions, extract rare concepts from big media collections.

## Lineage and context

Clipstral completes a steady progression in Mistral's open-model line: **Pixtral** (2024, first Mistral model handling images) → **Codestral Embed** (code search) → **Clipstral** (general multimodal embedding). It also feeds the European sovereign-AI narrative (OpenEuroLLM alliance and similar public initiatives), with Mistral valued at €11.7B after its ASML-led round.

## Practical takeaways

- If you need semantic search over mixed text/image/video corpora that must stay on-prem, Clipstral is currently the strongest single-model option in its size class — especially for multilingual collections, where English-centric embedders collapse.
- Budget one H100/H200-class GPU; index-time cost scales with collection size since every item gets encoded, so measure batch-encoding throughput on your hardware before committing (Mistral's protocol: bfloat16 + torch.compile at 448 px).
- Don't pick it if your workload is English-only text search (smaller specialists are competitive there) or pure image/video classification (larger models still lead).

## Diagram

![Clipstral shared vector space](diagram-clipstral-shared-vector-space.svg)

## References

- [Developpez: Mistral lance Clipstral (source article)](https://intelligence-artificielle.developpez.com/actu/389695/La-societe-francaise-d-IA-Mistral-lance-Clipstral-un-modele-a-poids-ouvert-pour-la-recherche-d-images-et-de-videos-1-24-milliard-de-parametres-sur-un-seul-GPU-et-gratuit-sous-licence-Apache-2-0/)
- [Mistral Multimodal Embed (aka Clipstral) on Hugging Face](https://huggingface.co/mistralai/Mistral-Multimodal-Embed-1B)
- [mistral/mistral-multimodal-embed GitHub repository](https://github.com/mistral/mistral-multimodal-embed)

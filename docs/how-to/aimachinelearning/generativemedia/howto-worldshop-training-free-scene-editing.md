---
title: WorldShop — training-free editing of interactive world-model scenes
diataxis: How-to Guide
domain: ai-machine-learning
topic: generative-media
source: arXiv
source_url: https://arxiv.org/abs/2612.41455
date: 2026-12-28
keywords:
- knowledge-base
- generative-media
- ai-machine-learning
- how-to
---
# WorldShop: Training-Free Scene Editing for Interactive World Models

## Overview

WorldShop edits content that has already been generated while an autoregressive world model continues to be explored. It uses the model's context memory as the editing interface, avoiding additional training or architectural changes. This makes persistent scene revision part of an ongoing navigation session rather than a separate offline editing stage.

## Problem Statement

Interactive world models can generate a new environment from a reference image, but revising an existing object is difficult. Specialized editing models require extra training, while offline pipelines interrupt the generation process and can lose continuity with the current exploration.

## Key Contribution

- Treats stored context memory as a mutable editing interface.
- Supports object replacement, insertion, removal, and restyling from text or reference images.
- Keeps edits consistent across later camera motion and revisits without retraining the world model.

## Editing Workflow

1. Project overlapping observations stored in the model's memory into a unified panorama.
2. Apply the requested edit to that panorama using a text instruction or reference image.
3. Synchronize the modified content across the stored latent history.
4. Resume autoregressive generation. The updated memory then guides subsequent frames, allowing the edit to persist when the camera moves or the scene is revisited.

This is the conceptual procedure reported by the paper. The abstract does not specify the panorama construction algorithm, synchronization hyperparameters, or a standalone implementation, so it should not be treated as a complete reproduction recipe.

## Results

The reported edit success is 97.0% locally and 99.0% globally, compared with 80.0% and 38.0% for the strongest baseline. These figures concern the authors' evaluation and should not be generalized to every world model or editing operation.

## Relevance to Our Domain

WorldShop is relevant to generative-media and world-model workflows because it separates persistent editing from model retraining. It also suggests a useful evaluation pattern: test whether an edit survives subsequent generation, camera motion, and scene revisits.

## References

- Paper: https://arxiv.org/abs/2612.41455
- PDF: https://arxiv.org/pdf/2612.41455
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41455

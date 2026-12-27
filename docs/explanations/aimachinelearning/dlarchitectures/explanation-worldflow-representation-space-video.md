---
title: 'WorldFlow: Generating Video World States Before Pixels'
diataxis: Explanation
domain: ai-machine-learning
topic: dl-architectures
source: HackerNews
source_url: https://tianxingwu.github.io/pages/WorldFlow/
date: '2026-12-27'
keywords:
- knowledge-base
- dl-architectures
- ai-machine-learning
- explanations
---
# WorldFlow: Generating Video World States Before Pixels

WorldFlow, presented as “States Before Pixels: Large-scale Text-to-Video Generation in Representation Space,” separates world-state modeling from visual rendering. A text-conditioned flow model first generates latent world states in native **V-JEPA 2.1** representation space. A second flow model then renders appearance in **VAE** latent space.

![WorldFlow two-space generation architecture](worldflow-architecture.svg)

## Why two representation spaces?

V-JEPA features emphasize object-level semantics and dynamics, while VAE latents are designed for reconstruction of color and texture. Keeping the state generator in the native V-JEPA space preserves the pretrained representation without an additional compression step. The renderer can then synthesize visual detail in the space intended for reconstruction.

The project page reports that the same generated state can be rendered not only as RGB video but also as depth, optical flow, segmentation, and human pose. Holding the state fixed while changing the rendering prompt is presented as a way to alter color, material, style, or lighting without additional training.

## Training in high-dimensional representation space

A five-second clip produces more than 5,000 V-JEPA tokens with 1,664 channels each. After layer normalization, the project describes the tokens as lying on a hypersphere:

- Euclidean flow matching connects noise and data with a straight line that can cut through the sphere.
- Riemannian flow matching follows the sphere's surface.
- The project reports that **Riemannian flow matching with velocity prediction (`v`-prediction)** achieved the lowest validation FVD at every checkpoint in its experiments.

## Reported results and significance

The project says WorldFlow was trained on more than four million videos and reports VBench scores of 83.00 semantic, 84.97 quality, and 84.58 overall, with the highest semantic score among the seven models evaluated. These are project-reported results, not independently reproduced here.

The architectural idea is broader than pixel generation: model a shared state containing semantics, geometry, and dynamics first, then specialize rendering for different output modalities. It is distinct from the existing KB note on O²LaF, which repurposes video diffusion transformers for latent action learning, although both use pretrained video representations.

## Source details verified against the project page

- The project citation lists **Tianxing Wu, Yuanzheng Ci, Kaixin Ding, Xin Tao, Pengfei Wan, and Ziwei Liu (2026)**.
- The interactive rendering workflow keeps the generated state fixed and changes the rendering prompt. Separately, the "Beyond RGB" workflow adapts the renderer to predict depth, optical flow, segmentation, and pose from the same state without requiring a text prompt; these are distinct workflows.

## References

- [WorldFlow project page: States Before Pixels](https://tianxingwu.github.io/pages/WorldFlow/)

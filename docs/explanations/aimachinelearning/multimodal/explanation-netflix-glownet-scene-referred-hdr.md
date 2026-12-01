---
title: 'Netflix GlowNet: Reconstructing Scene-Referred HDR from Low-Fidelity SDR Media'
diataxis: Explanation
domain: ai-machine-learning
topic: multimodal
source: Netflix TechBlog
source_url: https://netflixtechblog.com/how-netflix-turns-low-fidelity-media-into-production-grade-hdr-with-glownet-a13b8b1ae8da
date: 2026-12-01
keywords:
- knowledge-base
- multimodal
- ai-machine-learning
- explanations
---
# Netflix GlowNet: Reconstructing Scene-Referred HDR from Low-Fidelity SDR Media

## Overview
GlowNet is Netflix's image and video enhancement model that takes compressed, low-fidelity, display-referred 8-bit SDR media and reconstructs an uncompressed, high-fidelity, **scene-referred** representation: it removes compression artifacts, upsamples bit depth from 8-bit to 16-bit, expands dynamic range and color gamut, and upscales resolution to 4K — all in a single workflow. According to Netflix, GlowNet was the first video model ever to produce production-grade scene-referred HDR (first working version late 2024, iteratively improved with artist feedback).

## Why Scene-Referenced Matters
The core conceptual distinction driving the design:

- **Display-referred** data encodes what should appear on a display. Values are final: highlights may already be clipped, shadows compressed, and 8-bit steps turn gradients into banding once graded in post.
- **Scene-referred** data encodes the real world (the light that hit the scene). High-end production cameras capture this with higher bit depth, wider dynamic range, and wider gamut — the "latitude" that lets colorists change exposure and shape highlights/shadows without the image falling apart.

Most generative models output 8-bit sRGB/Rec.709 display-referred pixels: they look polished but lack grading latitude. The same problem hits archival footage, stock material, and consumer-camera footage. GlowNet's goal is not just "look better on screen" — it is to make the *underlying data* useful downstream, by bridging low-fidelity media into a color-managed production workspace (ACES).

## Architecture: Three Cooperating Engines
A monolithic model optimizing pixel fidelity and large-scale tonal/color shifts simultaneously would face conflicting objectives (e.g. "fixing" codec artifacts by shifting tone). GlowNet therefore decomposes enhancement into three modules:

1. **Structure Engine** — structural enhancement on degraded input *without changing color*: compression artifact removal, bit-depth upsampling, super-resolution. Tuned to avoid classic video-restoration failures: ghosting, banding, checkerboard patterns, text scrambling, flicker, color shifts — and critically, it does *not* "correct" intentional cinematographic blur (shallow depth of field, motion blur) that off-the-shelf SR models oversharpen.
2. **Scene Engine** — looks at the image as a whole and estimates scene luminance/color characteristics, predicting how the input should move toward a plausible scene-referred representation. It cannot recover photons never recorded, but models how light, color, and materials interact (sun vs. sky brightness at sunrise, foliage greens in sun vs. shadow, skin tone response to warm/cool light).
3. **Color Engine** — adjusts colors based on scene features to expand dynamic range and gamut; captures complex cross-channel conditional relationships using a mixture of 3D Gaussians defined in ACEScct color space.

Output is natively **ACES2065-1 scene-referred data**, which enters an ACES workflow directly and can later be transformed consistently for SDR, HDR, or other display targets — unlike HDR models that only produce display-referred output.

## Training Data: The HDR Media Table
Scene-referred output requires scene-referred training targets (display-referred HDR images are insufficient). Netflix built a curated, queryable high-dynamic-range wide-gamut media dataset ("the HDR media table") on top of its reusable data foundations for media ML. Pipeline: select representative frames from low-resolution proxies → retrieve clean scene-referred versions → normalize metadata → compute signals (image quality, content similarity) used to filter material and sample across subjects/capture conditions. The same table provides a consistent way to assess model behavior across content types and production readiness.

## Evaluation: Blind Study with Professional Colorists
GlowNet was evaluated in a blind study at EnergaCAMERIMAGE 2025 using DaVinci Resolve, comparing against conventional reconstruction and commercial HDR models (randomized order/labels). Findings:

- GlowNet images were **easier to grade**; participants matched reference looks more successfully.
- **Lowest rejection rate** among tested treatments (rejection = more VFX work, time, or asset replacement).
- Colorists treated **4K resolution as table stakes**; color depth and dynamic range mattered more than added pixels.

Latest version handles exposure adjustments from −3 to +3 stops without the image falling apart; feedback loop already improved shadow handling and expanded DR/gamut further.

## Operational Lessons from the Pilot
GlowNet is piloting with a small set of productions via Netflix's Media Production Suite (Video Enhancement and Upscaler Tool). Practical guidance:

- **Place the tool before creative work becomes expensive** — run on source elements before compositing/final color, not as a last pass over a finished grade.
- **Test on real material** with a documented fidelity issue; measure whether it actually saves effort or avoids rework.
- **Keep a human in the loop** — restoration is context-dependent; human review remains essential for any shot that may become a final pixel.
- **Workflow fit matters as much as model quality** — capabilities must meet artists in familiar, color-managed tools.

## Relevance to Our Domain
GlowNet is a concrete case study in why *data representation choice* (scene-referred vs. display-referred) can matter more than model accuracy: the same pixels are either dead ends or working material depending on the space they live in. The three-engine decomposition is a reusable pattern for multi-objective enhancement tasks where objectives conflict, and the blind colorist study is a template for evaluating generative media tools with the actual downstream consumers rather than on benchmark scores alone.

## References
- [Netflix TechBlog: How Netflix Turns Low-Fidelity Media into Production-Grade HDR with GlowNet](https://netflixtechblog.com/how-netflix-turns-low-fidelity-media-into-production-grade-hdr-with-glownet-a13b8b1ae8da)
- Related KB note: [Netflix Maps multimodal asset personalization](explanation-netflix-maps-multimodal-asset-personalization.md)

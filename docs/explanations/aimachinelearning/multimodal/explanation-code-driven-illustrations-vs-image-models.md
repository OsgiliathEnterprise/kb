---
title: 'Code-Driven AI Illustrations vs Bitmap Image Models: Why LLMs Write Code Instead
  of Pixels'
diataxis: Explanation
domain: ai-machine-learning
topic: multimodal
source: HackerNews
source_url: https://simonwillison.net/2026/Nov/28/code-driven-ai-illustrations/
date: 2026-12-03
keywords:
- knowledge-base
- multimodal
- ai-machine-learning
- explanations
---
# Code-Driven AI Illustrations vs Bitmap Image Models: Why LLMs Write Code Instead of Pixels

## Overview

A trend in frontier LLMs released in the second half of 2026 (Claude Opus 5.5, GPT-6 Astra, Gemini 4 Neon): they are substantially better at visual reasoning and creative design than their predecessors. The practical consequence — highlighted by Simon Willison on November 28, 2026 — is that **asking a text-output model to produce an image as code (SVG, HTML/CSS, canvas, Blender scripts, WebGPU shaders, PDF) now beats asking a bitmap image model for pixels** for most non-photorealistic work.

## The Concrete Example: An SVG Poster via Gemini 4 Neon

Willison's test prompt in AI Studio:

> `Create an SVG poster promoting the Kakapo recovery project, research details first, make the poster look really cool and give it a 1970s graphic design`

The workflow that produced a usable result:

1. Initial generation (AI Studio does not render SVGs, so the model cannot self-check visual mistakes without help).
2. `Make the kakapo a bit more realistic, especially the face (image search for references)` — the model used image search for reference material.
3. Iterative corrections with screenshots attached: `The text here doesn't fit the pill, fix it`.
4. The model ran Google searches for the conservation statistics and every number in the final poster checked out as correct (e.g., 2026 record of 325 birds alive, up from 51 in 1995).

The full transcript was exported from AI Studio as Markdown via a gist. The decisive property of the result: **everything is editable** — text can be edited directly in the SVG, or visually in Inkscape, Adobe Illustrator, or Boxy SVG.

## Why Code-Defined Images Beat Bitmaps for Design Work

| Dimension | Bitmap image models (SD, DALL-E, Midjourney; LLM-driven: Nano Banana, ChatGPT Images) | Code-defined images (SVG/HTML/canvas/scripts) |
| --- | --- | --- |
| Iteration | Multi-turn editing is now competent at preserving details | Direct edits to source; no drift between turns |
| Detail quality | Glitches appear on zoom-in | Vector/CSS precision, no pixel artifacts |
| Typography | Text shapes output directly by the model — no font-system consistency | Real fonts, real layout rules |
| Manipulability | Inherently flat: you can only describe changes in text or annotate the image | Individual elements/layers are addressable and directly manipulable |
| Remixing | Regenerate or re-prompt | Tweak, reuse, and remix by writing more code |

Notable counter-development: Ideogram 4.0 claims "bounding-box layout control" through structured JSON prompting — bitmap models are closing the gap on element-level control, but the output remains flat pixels.

## The Scope Is Wider Than SVG

A model hooked into a coding-agent environment can execute code to generate images, which opens the full range of image mechanisms representable as a file or script output: generated image files, HTML and CSS, 2D HTML Canvas elements, Blender scripts, WebGPU shaders, PDF. This is a key reason **vibe game development has exploded**: current frontier models create good-enough game assets (3D models, textures, sprites) entirely through code, and iterating on an asset means the model writes more code rather than re-rolling a generation.

## The Bitter-Lesson Framing

Willison had expected Anthropic to be at a structural disadvantage without a dedicated image model (OpenAI and Google shipped Nano Banana/ChatGPT Images and generative video). Instead, Claude now produces visually compelling presentations and website designs, and Claude Design provides a full design-system platform — all built on code-driven images. His framing: the specialist image model he assumed was necessary turned out to be unnecessary; general-purpose text-output LLMs "just kept getting more capable until they could handle visual design by writing code."

## Decision Heuristic

- **Photorealistic imagery** → dedicated image models still have their place.
- **Explanatory diagrams, editable poster designs, UI components, data visualizations, game assets** → code-driven generation is the better bet: editable, typographically consistent, remixable, and inspectable as source.

## References

- [Code-driven AI illustrations are more useful than images from dedicated image models (Simon Willison's Weblog)](https://simonwillison.net/2026/Nov/28/code-driven-ai-illustrations/)
- [Full kākāpō poster transcript (gist via markdown-svg-renderer)](https://tools.simonwillison.net/markdown-svg-renderer?url=https%3A%2F%2Fgist.github.com%2Fsimonw%2F0ee45eec7763782019cd20f571e4a7be)
- [Vibe game development (Willison, Oct 2026)](https://simonwillison.net/2026/Oct/28/vibe-game-development/)
- [Ideogram 4.0 model page](https://ideogram.ai/models/4.0/)

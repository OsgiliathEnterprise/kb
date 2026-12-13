---
title: Can image generation help visual reasoning? An empirical study
diataxis: Explanation
domain: ai-machine-learning
topic: multimodal
source: 'arXiv: Can image generation help visual reasoning? An empirical study (arXiv:2611.34935)'
source_url: https://arxiv.org/abs/2611.34935
date: 2026-11-25
keywords:
- knowledge-base
- multimodal
- ai-machine-learning
- explanations
---
# Can image generation help visual reasoning? An empirical study

*Xueyang Yu, Yifan Jing, Taiming Lu, Linrong Cai, Zhipeng Cai, Yunyang Xiong, Gabriel Sarch, Zhuang Liu. arXiv:2611.34935 (cs.LG; cs.CL; cs.CV), submitted 2026-11-25.*

## Overview
If language models "think in words," maybe multimodal models could think in images — generating a helper image to make a visual question easier to answer. This empirical study tests exactly that loop: a model describes the helper image it needs, a generator produces it, and the model answers using both the original and generated images. The headline result is negative: across 13 vision-language-model/generator pairs, generation *lowers* mean accuracy by 3.7 percentage points, with declines on nine of ten tasks.

## Problem Statement
There's an appealing hypothesis in multimodal agent design: when a VLM struggles with a visual question (spatial relations, transformations, counting scenarios), it could *imagine* an intermediate image — an annotated diagram, a rotated view, a highlighted region — and reason over that instead. The open question is whether current generation models are good enough for this to help rather than hurt.

## Key Contribution
- A systematic evaluation of the "generate-a-helper-image" pattern across **13 VLM + generator pairs** on 10 visual-reasoning tasks.
- Clear negative main result: mean accuracy drops **3.7 pp**, declining on **9 of 10 tasks**.
- Task-level nuance: repeated image *edits* behave differently across tasks — ChartQAPro and MathVista stay below their no-generation baselines even after multiple rounds, while ERQA gains ~3 points after ten edits.

## Technical Approach
The evaluation protocol has three stages per question: (1) the VLM describes what helper image would help answer the question; (2) a text-to-image generator renders it; (3) the VLM answers with both images in context. The authors vary the VLM, the generator, and the number of edit iterations, isolating whether the failure is in generation quality, in the VLM's ability to use generated content, or in the task type.

## Results
- **Mean accuracy −3.7 pp** across all 13 pairs; declines on 9/10 tasks.
- Unified models (single model doing both understanding and generation) do not escape this: BAGEL and Janus-Pro-7B each lose accuracy on eight tasks.
- The worst single case: on VSTAR, adding a generated image alongside the *same* planning hint costs **10.47 points** — the generated content actively distracts rather than informs.
- Iterative editing helps on some tasks (ERQA +3 after 10 edits) but not others (ChartQAPro, MathVista remain below baseline), so "just iterate more" is not a universal fix.

## Relevance to Our Domain
This is an important negative result for multimodal agent design: the "imagine it to understand it" pattern — attractive because it mirrors how humans sketch to think — does not pay off with current generators. For building VLM-based pipelines (document understanding, chart QA, spatial reasoning), the practical takeaway is that generated intermediate images are a *risk* to accuracy unless the task specifically rewards iterative visual editing. It also cautions against unified understand-and-generate models as a free lunch for reasoning: unification doesn't fix the generation-quality bottleneck.

## References
- Paper: https://arxiv.org/abs/2611.34935
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.34935
- Related KB notes: [Solve Vision with Code (coding agents)](explanation-solve-vision-with-code-coding-agents.md), [Unbundling multimodal vision encoding](explanation-unbundling-multimodal-vision-encoding.md)

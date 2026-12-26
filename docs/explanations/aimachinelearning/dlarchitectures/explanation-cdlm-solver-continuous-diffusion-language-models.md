---
title: 'CDLM-Solver: Continuous Diffusion Language Models Can Generate One Thousand
  Tokens in 16 Steps'
diataxis: Explanation
domain: ai-machine-learning
topic: dl-architectures
source: arXiv
source_url: https://arxiv.org/abs/2612.41338
date: 2026-12-24
keywords:
- knowledge-base
- dl-architectures
- ai-machine-learning
- explanations
---
# CDLM-Solver: Continuous Diffusion Language Models Can Generate One Thousand Tokens in 16 Steps

## Overview
CDLM-Solver is a training-free sampler for continuous diffusion language models. It changes how the sampler uses the network's token predictions so that positions reinforce compatible choices, allowing long text to be generated with far fewer network evaluations than conventional diffusion sampling.

## Problem Statement
Continuous diffusion language models generate text by iteratively denoising a continuous state. A probability-flow ODE sampler can integrate the model accurately, yet still produce incompatible combinations of individually plausible tokens when the model underestimates dependencies between positions. Native sampling also requires many function evaluations, which is expensive for long outputs.

## Key Contribution
- A training-free sampler that extrapolates changes in model predictions to strengthen feedback between token positions.
- A two-token analysis showing how feedback can favor compatible pairs and suppress mismatched pairs while the model is still undecided.
- A method for identifying a narrow noise range where inter-position influence is strongest and concentrating network evaluations there.
- Evaluation on LangFlow-OpenWebText, FLM, and two additional in-house CDLMs.

## Technical Approach
Generation starts from Gaussian noise at each position. The pretrained network predicts token distributions in parallel, and the sampler advances the state to a lower noise level. CDLM-Solver modifies the update by extrapolating prediction changes, so early feedback can influence later token choices. The final text is read out after denoising rather than emitted one token at a time. The paper's analysis connects this feedback to learned dependencies between positions and to the noise levels at which those dependencies matter most.

## Results
- Generated 1024-token passages on LangFlow-OpenWebText in 16 network function evaluations, a 45× speedup over 1024-step native sampling on the paper's H200 benchmark.
- At 16 NFEs, reduced generative perplexity by 33–57% relative to native 1024-step sampling across four model/dataset settings; within-sample entropy was higher in three of the four settings.
- At the same budget, reduced generative perplexity by a factor of 1.7–5.3 relative to the strongest training-free baseline. On FLM, it achieved lower perplexity than the trained few-step student.
- Blind LLM evaluations preferred CDLM-Solver over native sampling on both OpenWebText and LM1B.
- The sampler transferred to FLM and two additional in-house continuous diffusion language models with different representations and training objectives.

## Sampler details and implementation
CDLM-Solver extrapolates prediction changes to strengthen cross-position feedback, concentrates evaluations in a measured commitment window, discounts the influence of initial noise, and uses a distributional projection to limit excessive copying. These corrections do not require an extra network evaluation per step. The public repository includes PyTorch and fused CUDA/Triton implementations, model adapters, frozen 8/16/32-evaluation presets, reproduction instructions, and an autotuning interface; new models still require window and parameter calibration.

## Relevance to Our Domain
This note complements the KB's work on diffusion language models and efficient decoding. It is important to distinguish a sampler improvement from a model-training change: the same pretrained model can benefit without retraining, which makes the approach relevant to inference optimization and evaluation.

## References
- Paper: https://arxiv.org/abs/2612.41338
- HTML: https://arxiv.org/html/2612.41338
- Code: https://github.com/polyadic-research/cdlm_solver
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41338?fields=title,citationCount,year

## Grounding
Checked on 2026-12-26 against the arXiv full HTML and the public repository. Earlier abstract-only grounding was upgraded to full-text verification.

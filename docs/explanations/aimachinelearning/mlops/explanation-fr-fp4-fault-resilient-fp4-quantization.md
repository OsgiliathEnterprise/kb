---
title: 'FR-FP4: Designing a Fault-Resilient FP4 Quantization for LLMs'
diataxis: Explanation
domain: ai-machine-learning
topic: ml-ops
source: 'arXiv: FR-FP4: Designing a Fault-Resilient FP4 Quantization for LLMs (arXiv:2612.15379)'
source_url: https://arxiv.org/abs/2612.15379
date: 2026-12-10
keywords:
- knowledge-base
- ml-ops
- ai-machine-learning
- explanations
---
# FR-FP4: Why FP4-Quantized LLMs Need Fault Resilience Built In

## Overview
FR-FP4 is a **fault-tolerant FP4 quantization format** designed so that the memory/energy wins of 4-bit floating point survive contact with hardware faults. The authors first run **systematic bit-flip fault injection** across models quantized with different FP4 schemes to characterize where FP4 is fault-sensitive, then design the format (weights + scales encoding) guided by those findings to balance accuracy, numerical fidelity, and fault resilience.

## Problem Statement
LLMs are increasingly deployed in safety-critical settings where reliability matters as much as efficiency. FP4 delivers big memory/compute savings at high accuracy — but its **fault resilience was largely unexplored**. The obvious mitigation, ECC, imposes storage and energy overheads that *cancel out* the very benefits that motivated FP4 in the first place. So the question is not "add ECC" but "design FP4 so fewer bit flips matter."

## Key Contribution
- Empirical characterization: systematic bit-flip injection experiments over multiple FP4 quantization schemes, exposing which fields (weights vs. scale values) dominate perplexity degradation under faults.
- A re-designed FP4 format, FR-FP4, that embeds fault resilience into the quantization scheme itself rather than bolting on protection.
- Demonstration that resilience can be gained **without compromising the efficiency gains** of low-precision quantization.

## Technical Approach
Fault-injection-guided co-design: inject bit flips at controlled rates into quantized models, measure perplexity degradation ratio (R_ppl) per scheme, identify the sensitivity hot spots (notably scale values and weight encodings), then reshape the FP4 encoding so common single-bit faults map to small numerical perturbations instead of large magnitude changes.

## Results
- With faults on **3 % of scale values**: up to **1.39× lower R_ppl** than FP4 with plain E4M3 scales on LLaMA-3.1-8B.
- With faults on **3 % of weights**: **3.96× lower R_ppl** than NVFP4 on LLaMA-3.1-8B.

## Relevance to Our Domain
As we push FP4/NVFP4 inference (Blackwell-era serving, edge LLM deployments), reliability becomes an ops concern: silent corruption in safety-critical inference is an MLOps failure mode, not just an architecture paper topic. FR-FP4 gives a concrete baseline: quantify fault sensitivity of your quantization scheme before trusting FP4 in safety-critical serving, and prefer formats with structural resilience over ECC overlays.

## References
- Paper: https://arxiv.org/abs/2612.15379 (v1, 9 Dec 2026; cs.LG/cs.AR)
- Authors: Swastik Bhattacharya, Dipali Jain, Amisha Srivastava, Shamik Kundu, Sanjay Das, Samit Shahnawaz Miftah, Arnab Raha, Kanad Basu
- Related: [[explanation-revisiting-inference-time-scaling-quantized-llms]] (quantization quality at inference), [[reference-beyond-baseline-llm-code-benchmark]]

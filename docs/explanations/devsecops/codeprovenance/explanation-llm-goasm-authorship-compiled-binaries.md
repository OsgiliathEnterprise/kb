---
title: Behind the Assembly Line — LLM Authorship Detection Survives Go Compilation
diataxis: Explanation
domain: devsecops
topic: code-provenance
source: 'arXiv: Behind The Assembly Line: Detecting LLM Authorship in Compiled Go
  Binaries (arXiv:2612.22549)'
source_url: https://arxiv.org/abs/2612.22549
date: 2026-12-15
keywords:
- knowledge-base
- code-provenance
- devsecops
- explanations
---
# Behind the Assembly Line: LLM Authorship Fingerprints Survive Go Compilation

## Overview

LLMs are known to leave stylistic fingerprints in generated *source* code. This paper (Dubniczky, Balkányi, Bisztray & Tihanyi, Dec 2026) asks the forensically harder question: do those fingerprints survive **compilation**? Studying Go binaries — the dominant artifact form in cloud-native supply chains — the answer is a qualified yes, which opens the door to attributing AI-authored code even when only the binary is available.

## Problem Statement

Supply-chain investigations, malware triage, and license/attribution audits usually have compiled artifacts, not sources. If LLM stylistic signals vanish at compilation, provenance claims about shipped binaries are impossible; if they persist, binary-level authorship attribution becomes a real tool.

## Key Contribution

- **LLM-GoAsm dataset**: 5,000 compilable Go programs from five LLMs (GPT-5 Mini, Gemini 2.5 Flash, Grok Code Fast, Llama 4 Scout, Qwen 3 Coder) across 1,000 task-modifier combinations from 327 programming tasks. Each program ships in four representations: source, source-linked assembly, simplified source-linked assembly, and non-optimized simplified assembly.
- Benchmark of 5 traditional classifiers and 6 fine-tuned transformers (sliding-window and long-context strategies).

## Results

| Representation | Best model | Accuracy | Random baseline |
|---|---|---|---|
| Source code | Longformer | **90.21%** | 20% |
| Source code | ModernBERT / CodeT5 | 88.99% / 88.58% | 20% |
| Assembly (best individual) | — | **~60%** (60.96% on non-optimized simplified asm) | 20% |
| Simplified assembly, ensemble | XGBoost + fine-tuned CodeT5 | **64.32%** (+5.1 pp over best component) | 20% |

Assembly simplification mostly benefits transformer models; disabling compiler optimization yields the best single-classifier accuracy.

## Interpretation & Caveats

Roughly 60% five-way attribution on assembly (vs 20% chance) means per-model signals are real but degraded — usable as corroborating evidence in a provenance pipeline, not as a standalone verdict. Binary-level attribution also inherits the dataset's coverage limits (five models, Go only, unoptimized-heavy settings).

## Relevance to Our Domain

For DevSecOps and software supply chain, this is an emerging detection primitive: identifying LLM-generated components inside third-party Go binaries (SBOM gaps, undocumented AI contributions, malicious AI-generated dependencies). Datasets and code are public, making it reproducible.

## References

- Paper: https://arxiv.org/abs/2612.22549
- Dataset/code: Open Science appendix of the paper
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.22549?fields=citationCount,year

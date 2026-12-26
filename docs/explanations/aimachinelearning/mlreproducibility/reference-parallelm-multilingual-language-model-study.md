---
title: 'ParalleLM: Parallel Training Does Not Guarantee Parallel Learning Across Languages'
diataxis: Explanation
domain: ai-machine-learning
topic: ml-reproducibility
source: arXiv
source_url: https://arxiv.org/abs/2612.38076
date: 2026-12-23
keywords:
- knowledge-base
- ml-reproducibility
- ai-machine-learning
- explanations
---
# ParalleLM: Parallel Training Does Not Guarantee Parallel Learning Across Languages

## Overview
ParalleLM is a controlled study of cross-linguistic performance gaps. The authors train more than 200 monolingual language models from scratch on parallel data across ten typologically varied languages from six language families, systematically varying tokenization and vocabulary size. The central finding is that comparable data and training do not eliminate systematic differences between languages.

## Problem Statement
Apparent gaps between languages are often confounded by unequal training data, a single untuned tokenizer setting, or non-comparable evaluations. ParalleLM addresses those confounds so that language identity and typological properties can be studied separately from data quantity and preprocessing choices.

## Key Contribution
- A suite of over 200 monolingual models trained on parallel data.
- Ten languages from six families, with three tokenization algorithms and five vocabulary sizes systematically varied.
- Eight tasks evaluated with cross-linguistically comparable benchmarks.
- A follow-up analysis of 50 non-parallel models across data and model scales.

## Technical Approach
Each language has its own from-scratch monolingual model, but the training data are parallel across languages. The study varies tokenization algorithm and vocabulary size instead of leaving them fixed. Performance is compared on eight tasks using comparable benchmarks. A later analysis examines typological distance from English, especially word order, as a predictor of language rankings.

## Results
- An Arabic model trained on parallel data corresponding to 380 million English words barely matched English models trained on 100 million words in benchmark performance. Chinese models required about 3.8× more data to match corresponding English models.
- Tokenization, data quantity and quality, and the number of training updates partly explained differences within a language, but did not explain the overall ranking of languages. None of the three tokenization algorithms eliminated the cross-linguistic gaps.
- Language identity remained a significant predictor of performance, with higher average task scores for Indo-European languages in the paper's analysis.
- Typological distance from English, particularly word order, was a consistent predictor of language rankings in the follow-up analysis of 50 non-parallel models across data and model scales.
- The authors interpret the persistence of gaps as evidence that current mainstream architectures and tokenization schemes are unlikely to deliver cross-linguistic equity without broader changes.

## Study scale and releases
The full paper reports 150 monolingual models on PARALLEL-10 (10 languages × 3 tokenization algorithms × 5 vocabulary sizes) and 72 models on the PARALLEL-3 100M/380M scaling experiments, exceeding 200 models in total. The study was preregistered on OSF. Models and intermediate checkpoints are released on Hugging Face, with code on GitHub.

## Relevance to Our Domain
This is a reference for designing multilingual model evaluations without the usual data and tokenizer confounds. It is also a useful counterexample to the assumption that parallel training data automatically produce parallel learning across languages.

## References
- Paper: https://arxiv.org/abs/2612.38076
- HTML: https://arxiv.org/html/2612.38076
- Code: https://github.com/xiulinyang/paralleLM
- Models: https://huggingface.co/parallelm
- Preregistration: https://osf.io/xh2bv/
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.38076?fields=title,citationCount,year

## Grounding
Checked on 2026-12-26 against the arXiv full HTML, including the study design, scaling results, and release links. Earlier abstract-only grounding was upgraded to full-text verification.

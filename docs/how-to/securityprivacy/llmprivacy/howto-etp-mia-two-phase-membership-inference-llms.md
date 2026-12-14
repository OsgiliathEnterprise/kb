---
title: Enhanced Two-Phase Membership Inference Attacks on Large Language Models
diataxis: How-to Guide
domain: security-privacy
topic: llm-privacy
source: 'arXiv: Enhanced Two-Phase Membership Inference Attacks on Large Language
  Models (arXiv:2612.05728)'
source_url: https://arxiv.org/abs/2612.05728
date: 2026-12-03
keywords:
- knowledge-base
- llm-privacy
- security-privacy
- how-to
---
# Enhanced Two-Phase Membership Inference Attacks on Large Language Models

## Overview
This paper (accepted at TACL) introduces **ETP-MIA**, an enhanced *two-phase* membership inference attack that substantially outperforms prior state-of-the-art against large language models — including on short target texts where earlier methods are unreliable. Membership inference answers the question "was this specific piece of data in the model's training set?" — a core privacy property. Beyond the method, the authors run a concrete real-world audit: they apply ETP-MIA to **LLaMA3-70B** and identify copyrighted books whose memorization signals are consistent with membership in its pre-training data, turning an attack technique into a practical tool for privacy auditing. Code is publicly available (github.com/trusthlt/ETP-MIA).

## Problem Statement
Membership inference attacks (MIA) reveal whether particular data points were used to train a model, exposing memorization and enabling downstream risks (data-provenance leakage, copyright exposure, sensitive-record disclosure). Existing LLM-targeted MIAs are not robust across text lengths and domains: many require large documents to produce reliable results, do not generalize across datasets, and individual signals show high false-positive rates or redundancy on short inputs. On temporally split evaluation sets, even blind baselines that never look at the model can outperform raw MIA scores. The paper targets that gap with a two-phase method that selects which signals actually carry discriminative power before combining them.

## Key Contribution
- **ETP-MIA:** an enhanced two-phase membership inference attack (gray-box: assumes token-level logit/probability access) that significantly outperforms state-of-the-art MIAs on LLMs, even on short lengths of target text.
  - *Phase 1 — Calibration:* on a proxy dataset with known membership labels, extract **d≈34 MIA scores** per chunk from the target LLM (Zlib, Perplexity, Reference Likelihood, Min-K%, Min-K%++, ReCaLL, ConReCall, plus the paper's new **TokMI** token-level surprise-distribution score), run information-theoretic feature selection (CMI/KNN/mRMR) to keep k non-redundant discriminative signals, train an ensemble aggregator (stacking), and calibrate a decision threshold via the Anderson–Darling test with Youden's J.
  - *Phase 2 — Inference:* on target text with unknown membership, compute only the selected scores, apply the same aggregation, and decide — chunk-level by direct threshold, document/book-level by comparing chunk score distributions against a non-member reference with the Anderson–Darling test.
- **Why feature selection matters:** MIA signals differ hugely in informativeness — ConReCall clearly separates member from non-member tokens, while Reference likelihood provides virtually no discriminative information. Selecting and prioritizing useful signals is what drives the gains (at the cost of computing all individual scores).
- **Real-world audit of LLaMA3-70B:** ETP-MIA identifies several copyrighted books in its training set (22 candidate books: 4 detected by the best pipeline, proxy AUROC 0.984; per-book consensus up to 87% across 60 aggregator methods), with control experiments showing the signals cannot be explained by text age or other properties unrelated to membership — while an Apertus-70B control yields 0 detections.

## Technical Approach
The two-phase design separates *learning which signals work* from *applying them*. Phase 1 operates on proxy data whose membership labels are known: for each chunk, a feature vector of ~34 token-level scores is extracted from the target LLM; an information-theoretic selector (CMI by default) reduces it to k non-redundant signals; a stacking ensemble aggregates them into per-chunk membership scores; and a threshold τ is calibrated on proxy books using Youden's J. Phase 2 applies exactly that configuration to unknown target text: only the selected scores are computed, the same aggregator produces chunk scores, and book-level decisions compare the chunk score distribution against a non-member reference (Anderson–Darling statistic). The method is deliberately agnostic to which individual signals win — on WikiMIA/Pythia-6.9B the base AUROC reaches 0.918 with CMI+STACK, and permutation feature importance ranks ConReCall and TokMI as the dominant signal families.

## Results
- **Benchmarks:** across three datasets (AUROC as main metric), ETP-MIA significantly outperforms state-of-the-art baselines and works on short target texts where prior methods need large documents or fail to generalize.
- **LLaMA3-70B audit:** 22 candidate copyrighted books; the best pipeline (CMI+STACK) detects 4 with proxy AUROC 0.984, versus 1–17 "detections" from individual signals (Zlib 13 and Reference 17 are false-positive-heavy); a permutation test gives p=0.003; target-book consensus across 60 aggregator methods: *Side Jobs* 87%, *A Tale Dark & Grimm* 83%, *The Silent Patient* 82%, *Still Missing* 70%; Apertus-70B control: 0 detections.
- **Practical implication:** existing privacy protections for LLMs are insufficient against this stronger attack, motivating more robust defenses — and the pipeline is a usable auditing instrument, not merely an academic result.

## Relevance to Our Domain
A directly applicable technique for **LLM privacy auditing** — useful both offensively (red-teaming a model's memorization) and defensively (verifying that fine-tunes or RAG pipelines don't leak sensitive records). It slots alongside our existing notes on string-based likelihood-ratio MIA and statistical training-data auditing, and strengthens the case for robust privacy safeguards in any LLM deployment that ingests proprietary or regulated data.

## Related Notes
- [String-LRA: Membership Inference via LLM Table Synthesis](howto-string-lra-membership-inference-llm-table-synthesis.md) — another MIA construction; compare two-phase feature-selected ensembling vs likelihood-ratio approaches.
- [Statistical Training-Data Auditing of LLMs](../../../explanations/securityprivacy/llmprivacy/explanation-statistical-training-data-auditing-llms.md) — the auditing framing that ETP-MIA operationalizes.
- [Exact Training-Data Theft in Federated Learning](../../../explanations/securityprivacy/llmprivacy/explanation-exact-training-data-theft-federated-learning.md) — related memorization/extraction risk in a different training regime.

## References
- Paper: https://arxiv.org/abs/2612.05728 (Mohammadi & Habernal, Ruhr University Bochum; accepted to TACL)
- Code: https://github.com/trusthlt/ETP-MIA
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.05728

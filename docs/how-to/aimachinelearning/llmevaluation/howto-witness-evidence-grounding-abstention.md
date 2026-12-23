---
title: Evidence Grounding Without the Global Caution Shortcut
diataxis: How-to Guide
domain: ai-machine-learning
topic: llm-evaluation
source: 'arXiv: Evidence Grounding Without the Global Caution Shortcut (arXiv:2612.37616)'
source_url: https://arxiv.org/abs/2612.37616
date: '2026-12-23'
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- how-to
---
# Evidence Grounding Without the Global Caution Shortcut — WITNESS

## Overview

WITNESS studies whether language models can remain helpful when evidence is incomplete without automatically refusing every question. The authors observe that conventional cross-entropy fine-tuning can teach a global “be cautious” shortcut: the model becomes less willing to answer even when the evidence is sufficient. WITNESS instead uses paired answerable and evidence-missing examples, counterfactual comparisons and cross-question pooling to separate evidence-grounded abstention from general refusal. The paper includes training and evaluation code.

## Problem Statement

A model that refuses too often fails the answerability side of grounding; a model that answers too often fails the missing-evidence side. Ordinary supervised training does not reliably enforce that distinction because shared-context gradients can reward a blanket caution response. The goal is therefore not merely to increase refusals, but to learn *when* to abstain while preserving the model's ability to answer.

## Key Contribution

- A training procedure that factors out the step-0 answer likelihood before learning the evidence gate.
- Counterfactual and cross-question comparisons that cancel shared-context pressure toward global caution.
- Evaluation with calibrated cross-entropy, DPO, GRPO, activation probes, full fine-tuning and a 14B model.
- Results on multi-hop refusal, Daily-Unk and SQuAD2 under both 1:1 and 15:1 answerable-to-unanswerable ratios.

## Technical Approach

Use minimal pairs or related questions whose context is shared but whose answerability differs. Preserve the initial answer likelihood so that the gate does not simply suppress all generation. Compare counterfactual outcomes and pool signals across questions, rather than treating each example as an independent global instruction to refuse. The released code is the authoritative reference for the exact loss, pooling and preprocessing implementation.

## Procedure

1. Construct answerable and evidence-missing pairs with matched contexts and evaluate them under the same model settings.
2. Retain the step-0 likelihood as a safeguard for answer generation.
3. Apply counterfactual and cross-question pooling to the evidence-gate signal.
4. Train and compare against calibrated cross-entropy, DPO, GRPO, probes and full fine-tuning across random seeds.
5. Measure multi-hop refusals, low-false-positive recall, AUROC/TPR and performance under different answerable/unanswerable ratios.

## Results

The authors report **5–9× fewer refusals on multi-hop questions**. On Daily-Unk, true-positive rate at a 5% false-positive rate rises from **35.3% to 50.6%**. MuSiQue at a 7:1 ratio improves by **8.2 percentage points**. The method also trades 0.7–1.2 points of AUROC (6.3–6.5 points of TPR at 10%) on 1:1 SQuAD2 for the improved missing-evidence behavior, while performance is described as comparable at the 15:1 ratio. These figures are reported by the paper, not independently reproduced here.

## Relevance to Our Domain

This is useful for LLM evaluation and reliable agent design: it supplies a concrete training/evaluation workflow for systems that must distinguish insufficient evidence from a hard question. It also highlights an important benchmark-design issue—answerable/unanswerable ratios can change the apparent trade-off and should be reported alongside the metrics.

## References

- Paper: https://arxiv.org/abs/2612.37616
- Code: https://github.com/softprior/WITNESS
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.37616
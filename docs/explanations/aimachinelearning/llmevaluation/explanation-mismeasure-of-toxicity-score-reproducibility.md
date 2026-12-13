---
title: 'The Mismeasure of Toxicity: Most Published Scores Cannot Be Identified, Reproduced,
  or Validated'
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: 'arXiv: The Mismeasure of Toxicity: Most Published Scores Cannot Be Identified,
  Reproduced, (arXiv:2612.13623)'
source_url: https://arxiv.org/abs/2612.13623
date: 2026-12-10
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# The Mismeasure of Toxicity: Most Published Scores Cannot Be Identified, Reproduced, or Validated

## Overview

Researchers measure harmful speech and evaluate LLMs with automated toxicity scores from Perspective API, moderation endpoints, guard models, open classifiers, and LLM judges. Every such score depends on a tool, its version, and its configuration — yet published studies almost always present scores as if they were a **property of the text**. With Perspective API shutting down at the end of 2026, this audit asks under which conditions published results can still be validated, and finds the answer is uncomfortable: a small minority. The paper's three studies quantify the failure and motivate **ToxTrace**, a reporting schema released together with **386 million scores over 17 million texts from 520 datasets**.

## Problem Statement

The paper defines an ordering of preconditions for a meaningful score:

1. **Identifiability** — the score must be named at the version, checkpoint, or query date.
2. **Reproducibility** — obtainable again, or archived together with its text.
3. **Validity** — only assessable once 1 and 2 hold.

Published practice breaks step 1 for most scores, which silently invalidates everything downstream (cross-paper comparisons, safety gates, deployment decisions).

## Key Contribution — the three studies

1. **Census**: of **8,215 papers** containing **21,729 instrument uses**, only **11.3%** of uses are identifiable and only **6.8%** also report the configuration needed to reproduce them; excluding in-house models, identifiability rises only to **24%**.
2. **Rescoring**: re-scoring **52 datasets** with archived scores shows that **proprietary instruments drift without having a version** (Perspective's German scores fell by **0.32 since 2024**) and that instruments **hardly separate the constructs they claim to measure**.
3. **Author survey (177 authors)**: most recorded instrument versions but did not report them; only **37%** can still reproduce their own measurements; **53%** assume scores from the same instrument are comparable over time (contradicted by study 2); only **23%** knew of Perspective's shutdown.

## The Fix: ToxTrace

**ToxTrace** is a reporting schema that links **every score** to its instrument, version-or-query-date, configuration, and construct, and **converts to existing evaluation metadata formats** — so adoption doesn't require abandoning current eval pipelines. The authors release 386M scores on 17M texts from 520 datasets in this schema, giving the community a corpus to migrate legacy results into it.

## Relevance to Our Domain

This attacks the layer *below* every evaluation note in this topic: if the metric is untraceable and drifting, benchmark conclusions are decoration. Practical takeaways for our eval harnesses: record instrument id + version/checkpoint or query date + configuration with every toxicity/safety score (ToxTrace-style metadata), never treat scores across tool versions as comparable, and treat any external paper's toxicity numbers as unvalidated unless they name version and configuration. The Perspective shutdown at end-2026 makes migration planning immediate, not theoretical.

## References

- Paper: https://arxiv.org/abs/2612.13623 — David Hartmann, Anna Ricarda Luther, LK Seiling, Dimitri Staufer, Manuel Tonneau, Jan Batzner (8 Dec 2026; 73 pages, 7 figures, 29 tables)
- Code & supplementary material: https://github.com/dawiethart/mismeasure-of-toxicity
- ToxTrace dataset (386M scores / 17M texts / 520 datasets): https://huggingface.co/datasets/Perspective-Successor/toxtrace
- Related notes: `example-mcnemar-paired-model-comparison.md`, `explanation-anytime-valid-self-consistency-correlated-rollouts.md` (this topic)

> Verified against the arXiv abstract by KB Zookeeper, 2026-12-10: all three study figures (11.3%/6.8%/24% identifiability; German drift −0.32 since 2024; survey 37%/53%/23%) match the paper.

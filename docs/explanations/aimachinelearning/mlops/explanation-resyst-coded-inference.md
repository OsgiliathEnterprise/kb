---
title: 'ReSyst: Model-Agnostic Systematic Coded Inference'
diataxis: Explanation
domain: ai-machine-learning
topic: ml-ops
source: 'arXiv: ReSyst: Model-Agnostic Systematic Coded Inference (arXiv:2612.37644)'
source_url: https://arxiv.org/abs/2612.37644
date: '2026-12-26'
keywords:
- knowledge-base
- ml-ops
- ai-machine-learning
- explanations
---
# ReSyst — Model-Agnostic Systematic Coded Inference

## Overview

Prediction serving must tolerate stragglers and erroneous predictions caused by hardware faults or malicious workers. Replication tolerates S stragglers and E Byzantine workers with S+2E+1 copies of each of K queries. Coded inference reduces worker count by sending query combinations, but nonlinear models create a coding mismatch: the prediction on a combination need not equal the combination of predictions.

## Related approaches

Learned parity models (ParM) approximate these combinations but must be trained per deployed model and handle only stragglers. ApproxIFER is model-agnostic: it encodes with Berrut's rational interpolant and fits a rational function per output, using 2(K+E)+S workers when E>0.

## ReSyst construction

The paper shows that Berrut codes are generalized Reed–Solomon codes at any distinct nodes. Because the denominator is known, affine-model predictions can be recovered exactly from K+2E+S workers—K fewer than the stated replication baseline—with one error locator shared by all outputs. ReSyst sends queries to systematic workers and, with at least 2K workers, slightly offset coded queries to parity workers to keep the coding mismatch small.

The abstract also reports a limitation: model-agnostic schemes with fewer workers than replication cannot make worst-case errors over Lipschitz models arbitrarily small.

## Reported experiment

With 12 queries and two randomly located Gaussian faults, ReSyst with 24 workers outperforms ApproxIFER with 28 workers by 2.8–27.1 percentage points across all tasks. On speech with 28 workers, accurate localization alone gains 3.3 points over ApproxIFER, whereas the encoding and reconstruction contribute a 28.3-point gain. This separates localization quality from coding/reconstruction quality.

## Decoder and mismatch details

For affine models, the generalized Reed–Solomon structure permits exact prediction recovery from `K+2E+S` workers, with one error locator shared across outputs. This compares with the replication baseline's `K(S+2E+1)` workers. For nonlinear models, ReSyst places parity nodes slightly away from systematic nodes (the experiments use `δ=0.01`) to bound coding mismatch approximately as `O(δ)`; exact recovery is not claimed.

The decoder combines an algebraic error locator with bounded single-worker exchanges. Localization for nonlinear models remains empirical: the paper reports that eliminating a query's entire nearby worker cluster can leave that query's accuracy near chance even with perfect fault localization. The experiments cover six image, speech, and text tasks with 12 queries and two randomly located Gaussian faults.

## References

- [arXiv abstract — arXiv:2612.37644](https://arxiv.org/abs/2612.37644)
- [arXiv HTML full text](https://arxiv.org/html/2612.37644)
- [arXiv PDF](https://arxiv.org/pdf/2612.37644)
- [DOI: 10.48550/arXiv.2612.37644](https://doi.org/10.48550/arXiv.2612.37644)

---
title: 'webProgramBench: Can Coding Agents Reconstruct Live Applications from Scratch
  via Black-Box Interaction?'
diataxis: Explanation
domain: software-engineering
topic: ai-assisted-dev
source: 'arXiv: webProgramBench: Can Coding Agents Reconstruct Live Applications from
  Scratch via Black-Box Interaction? (2612.44359)'
source_url: https://arxiv.org/abs/2612.44359
date: '2026-12-29'
keywords:
- knowledge-base
- ai-assisted-dev
- software-engineering
- explanations
---
# webProgramBench: Can Coding Agents Reconstruct Live Applications?

## Overview

webProgramBench is an execution-based benchmark for testing whether coding agents can reconstruct a real, running application from scratch using only black-box interaction. The agent must explore the reference application and produce a deployable implementation without access to its source code.

## Problem Statement

Existing software-development benchmarks often measure isolated requirements, visual similarity, selected functional checks or model-based judgments. Those approaches can leave room for shortcut solutions that pass evaluation without reconstructing the complete application behavior.

## Key Contribution

- Uses black-box exploration rather than source-code access.
- Requires a deployable reconstruction instead of a frontend-only mock.
- Verifies interface, service and persistence behavior together through a cross-layer protocol.
- Provides 40 real-world applications across six domains.
- Generates 14,302 verified executable tests containing 526,229 assertions.

## Technical Approach and Reference Metrics

The evaluation pipeline has the agent actively explore a live reference application and then reconstruct its behavior. A cross-layer test protocol jointly checks the user interface, service behavior and persistence so that a visually convincing frontend cannot pass by itself. The reference implementations total 18,510,582 lines of code. The abstract defines 95% test pass rate as the threshold for near-complete reconstruction.

## Results

Five leading LLMs were evaluated. None reached the 95% pass-rate threshold on any application, leading the authors to conclude that frontier models remain far from complete real-world application reconstruction. The abstract does not report individual model scores.

## Reference Values

- Applications: 40, spanning six domains.
- Reference implementation size: 18,510,582 lines of code.
- Verified executable tests: 14,302.
- Assertions: 526,229.
- Near-complete reconstruction threshold: 95% test pass rate.
- Evaluated leading LLMs: 5; none reached the threshold on any application.

## Relevance to Our Domain

This benchmark is a reference for evaluating autonomous, closed-loop software engineering beyond repository patching. It is especially useful for measuring whether an agent can reproduce behavior and persistence across an entire application rather than only imitate its appearance.

## References

- Paper: https://arxiv.org/abs/2612.44359
- Project: https://webprogrambench.com/
- Code: https://github.com/NJUNLP/webProgramBench
- DOI: https://doi.org/10.48550/arXiv.2612.44359
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.44359

## Grounding

Checked on 2026-12-29 against the arXiv abstract page and API record. This is an original synthesis based on the abstract; no full-text reproduction or independent result verification was attempted. Semantic Scholar citation lookup and targeted related-work searches were unavailable.

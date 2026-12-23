---
title: 'LLM Agents for EDA: From-Scratch Placement and Routing'
diataxis: Explanation
domain: software-engineering
topic: ai-assisted-dev
source: 'arXiv: LLM Agents for EDA: From-Scratch Placement and Routing (arXiv:2612.35488)'
source_url: https://arxiv.org/abs/2612.35488
date: '2026-12-23'
keywords:
- knowledge-base
- ai-assisted-dev
- software-engineering
- explanations
---
# LLM Agents Can Beat Commercial EDA Tool from Scratch

**Authors:** Ming Chen and 11 co-authors

## Overview

Instead of only tuning parameters in an existing Electronic Design Automation (EDA) flow, this paper asks whether an LLM agent can design and implement placement and routing algorithms directly in C++. The reported experiments use PPA (power, performance, area) and verification feedback to build tools without an existing EDA engine, then compare the resulting layouts with OpenROAD and a leading commercial flow.

## Problem Statement

Physical design strongly influences a chip's power, performance, and area. AI-for-EDA has often focused on improving existing flow parameters, which leaves the underlying algorithmic design largely intact. The paper investigates a stronger claim: an agent can author the algorithms and their implementation itself, improve them across tasks, and transfer the resulting engineering scaffold to new designs.

## Key Contribution

- Builds separate C++ placement and routing tools guided by PPA and verification feedback.
- Co-optimizes placement and routing inside one codebase rather than treating the stages independently.
- Maintains a shared tool codebase and playbook of engineering skills across designs, supporting recursive self-improvement and transfer.
- Reports an open contest result for a post-placement timing optimizer and experiments with 3D stacking.

## Technical Approach

For seven RISC-V designs at 45 nm and 7 nm, GPT-6.3-Astra developed the tools using only PPA and verification feedback. A shared scaffold accumulated across five public designs; on an unseen design, the agent reused that scaffold rather than starting over. All five tested open-weight models could also adapt the tool and produce DRC-free layouts for the unseen design. A separate post-placement timing optimizer was developed in eight hours, and the 3D experiments compared stacked layouts with a commercial 2D baseline.

## Results

The paper reports that:

- The generated tools outperformed both OpenROAD and the commercial baseline on all five PPA metrics, with zero DRC and DRV violations.
- Setup timing was met in 12 of 14 cases, compared with 10 for the commercial flow.
- On an unseen design, the reused scaffold beat the commercial flow on all five PPA metrics with a 1.81× speedup.
- The eight-hour timing optimizer outperformed the ISPD 2026 human winner on all 12 contest benchmarks.
- All eight face-to-face 3D layouts passed verification and had roughly a 40% smaller per-die footprint than the commercial 2D baseline; five matched or improved setup timing, power, and routed wirelength.

These are paper-reported results on the specified designs and contests, not evidence that LLM-authored tools will automatically replace commercial EDA flows on every chip project.

## Relevance to Our Domain

The note is relevant to AI-assisted software development because it examines a full engineering loop: author code, verify it, retain useful design decisions, and transfer them to a new problem. It also raises the evaluation bar for coding agents — physical-design correctness and timing results are stronger signals than a fluent generated program alone.

## References

- Paper: https://arxiv.org/abs/2612.35488
- HTML: https://arxiv.org/html/2612.35488v1
- PDF: https://arxiv.org/pdf/2612.35488
- DOI: https://doi.org/10.48550/arXiv.2612.35488
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.35488

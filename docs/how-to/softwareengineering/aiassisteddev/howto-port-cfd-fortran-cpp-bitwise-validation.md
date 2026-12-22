---
title: Porting a Production CFD Code from Fortran to C++ Using a Self-Hosted LLM with
  Bitwise Validation
diataxis: How-to Guide
domain: software-engineering
topic: ai-assisted-dev
source: 'arXiv: Porting a Production CFD Code from Fortran to C++ Using a Self-Hosted
  LLM with Bitwise Validation (arXiv:2612.30539)'
source_url: https://arxiv.org/abs/2612.30539
date: 2026-12-22
keywords:
- knowledge-base
- ai-assisted-dev
- software-engineering
- how-to
---
# Porting a Production CFD Code from Fortran to C++ Using a Self-Hosted LLM with Bitwise Validation

**Authors:** Kengo Suzuki , Takeshi Iwashita , Kenya Kitada , Ryoichi Kurose

## Overview

This case study ports a real-world CFD code of approximately **110,000 lines of Fortran to C++** using a self-hosted LLM and a general-purpose coding agent. It examines both whether production-scale porting is feasible with this setup and whether a “vibe coding”-like approach works when humans provide instructions without directly writing, editing or reviewing code, including test scripts. The acceptance criterion is **bitwise identity of numerical outputs**.

## Problem Statement

- Production-scale legacy scientific code is difficult to port reliably with general-purpose coding agents.
- A self-hosted model and agent must operate stably over a long migration.
- Bitwise validation is only as useful as the test conditions and numerical outputs chosen for comparison.

## Key Contribution

- A production-scale Fortran-to-C++ port using a **self-hosted DeepSeek-family model with OpenCode**.
- Evaluation of a human-in-the-loop-free, instruction-only “vibe coding”-like approach.
- Use of **bitwise-identical numerical outputs** as the acceptance criterion.
- A case study of both feasibility and operational limitations.

## Technical Approach

1. Use a self-hosted DeepSeek-family model with the OpenCode agent.
2. Give humans instructions without directly writing, editing or reviewing code or test scripts during the port.
3. Use bitwise identity of Fortran and C++ numerical outputs as the acceptance criterion.
4. Independently validate the ported implementation under the tested conditions.
5. Track operational stability and carefully select verification conditions and outputs. The paper motivates self-hosting because research code may be confidential, and notes that C++ frameworks such as Kokkos and RAJA can support future accelerator portability.

## Results

- The porting process took **18 active days** and consumed approximately **7.2 billion tokens**, including **7.0 billion cached tokens**.
- Independent validation confirmed that the Fortran and C++ implementations produced **bitwise-identical numerical outputs under the tested conditions**.
- The study demonstrates feasibility of both the self-hosted LLM/agent approach and the instruction-only approach.
- Stable operation of the self-hosted LLM and agent remained challenging, and the effectiveness of bitwise validation depended on the test conditions and numerical outputs examined.

## Relevance to Our Domain

This is especially relevant to scientific-computing and CFD modernization. The important pattern is to combine LLM-assisted translation with a strict reference oracle and explicit verification conditions. The 18-day effort and token consumption also show that production-scale porting remains an operational challenge, not just a code-generation problem.

## References

- Paper: https://arxiv.org/abs/2612.30539
- Full text: https://arxiv.org/html/2612.30539v1
- PDF: https://arxiv.org/pdf/2612.30539
- DOI: https://doi.org/10.48550/arXiv.2612.30539 — subject cs.SE.
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.30539

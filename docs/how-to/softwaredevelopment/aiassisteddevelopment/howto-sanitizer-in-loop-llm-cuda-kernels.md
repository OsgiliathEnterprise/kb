---
title: 'Correct but Unsafe: Memory- and Thread-Safety Violations in LLM-Generated
  CUDA Kernels'
diataxis: How-to Guide
domain: software-development
topic: ai-assisted-development
source: 'arXiv: Correct but Unsafe: Memory- and Thread-Safety Violations in LLM-Generated
  (arXiv:2612.06798)'
source_url: https://arxiv.org/abs/2612.06798
date: 2026-12-07
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- how-to
---
# Correct but Unsafe: Memory- and Thread-Safety Violations in LLM-Generated CUDA Kernels

## Overview
LLM coding agents and agentic optimization loops now produce GPU kernels in minutes, and leaderboards accept a kernel once it passes a handful of functional tests. This NVIDIA-affiliated study — the first large-scale empirical audit of this gap — finds that **about one in seventeen test-passing kernels** is memory- or thread-unsafe, and shows that putting a sanitizer inside every round of the generation loop nearly eliminates the problem. This note turns the paper's method into a repeatable verification procedure.

## Context (why a procedure is needed)
Across eight frontier and open-weight models, two public benchmarks, a production agentic framework, and agentic optimization loops:
- ~1/17 of kernels that **pass their tests** read out of bounds, read uninitialized memory, or contain a data race.
- Nearly half of those unsafe kernels return **correct outputs despite the violation** — functional tests cannot catch them.
- Half of the violations trigger only at **untested inputs**, so even a sanitizer run on the test inputs misses them.

## How-to: Sanitizer-in-the-loop verification for LLM-generated CUDA kernels
1. **Do not trust functional acceptance.** Treat "passes benchmark tests" as necessary but nowhere near sufficient; assume a non-trivial fraction of accepted kernels has latent OOB reads, uninitialized reads, or races.
2. **Run a memory/thread sanitizer (compute-sanitizer-class tooling) on every candidate kernel**, not just the final one. The paper's key result: checking safety in *every round* of an agentic optimization loop cut GPT-6 Sol's unsafe final kernels from **17 to 2 of 157**. In practice this means the CUDA toolkit's `compute-sanitizer` suite, whose tools map directly onto the three violation classes found in the audit:
   - `memcheck` — out-of-bounds / misaligned memory accesses and GPU hardware exceptions (the OOB-read class);
   - `initcheck` — reads of uninitialized global memory (the uninitialized-read class);
   - `racecheck` — shared-memory data-access hazards that can cause data races (the race class);
   - `synccheck` — invalid use of synchronization primitives (worth running on any kernel with barriers/cooperative groups).
   Invoke all four per candidate; a kernel is only as safe as the union of their reports.
3. **Feed sanitizer violations back into the loop** as rejection feedback so the agent regenerates or repairs, rather than accepting the kernel and checking once at the end.
4. **Do not rely on the benchmark's own inputs.** Half of violations appear only at untested inputs — extend sanitizer runs with boundary/edge inputs (empty tensors, odd sizes, unaligned offsets, extreme block/grid configs) beyond what the tests use.
5. **Budget the overhead honestly.** The simplest safety check cost a **14% speed penalty** on accepted kernels — an acceptable trade for production kernels, but a number to record in the acceptance report.
6. **Audit leaderboard/framework outputs retroactively.** Kernels previously accepted by any agentic optimization pipeline (including production frameworks tested in the paper) should be re-run under the above procedure before deployment.

## Verification
Acceptance gate: zero sanitizer errors across the extended input set. The paper's before/after — 17/157 → 2/157 unsafe kernels under per-round checking — is the reference outcome for a properly instrumented loop.

## Pitfalls
- **Correct output ≠ safe kernel**: nearly half of violating kernels produced right answers, so output-diffing is useless as a safety signal.
- **Sanitizer on tested inputs only** misses ~50% of violations; input-set coverage is the hidden variable.
- Late-stage (final-kernel-only) checking is far weaker than per-round checking; the loop itself needs the safety signal.

## Relevance to Our Domain
- Directly actionable for any workflow where agents generate GPU/accelerator code (kernel optimization loops, ML infra automation): add sanitizer gates to the agent's own loop, not just CI.
- Fits the KB's AI-assisted-dev trust-and-verification track: functional benchmarks systematically overstate the quality of generated systems code.

## References
- Paper: https://arxiv.org/abs/2612.06798 (v1, submitted 2026-12-04)
- Authors include Rajan Yadav, Bodhisatwa Chatterjee, Siva Kumar Sastry Hari, Christos Kozyrakis (NVIDIA)
- NVIDIA Compute Sanitizer user guide (memcheck/racecheck/initcheck/synccheck tool semantics): https://docs.nvidia.com/cuda/compute-sanitizer/index.html
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.06798?fields=citationCount,year

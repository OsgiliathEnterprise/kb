---
title: SysWeaver — Synthesizing Kernel Fuzzing Harnesses by Mining User-Space Utilities
diataxis: How-to
domain: security-privacy
topic: fuzzing
source: 'arXiv: SysWeaver: Mining User-space Utilities for Kernel Fuzzing (arXiv:2612.27584)'
source_url: https://arxiv.org/abs/2612.27584
arxiv_id: '2612.27584'
date: 2026-12-20
keywords:
- knowledge-base
- fuzzing
- kernel-security
- syzkaller
- security-privacy
- how-to
visibility: public
---
# SysWeaver: Mining User-Space Utilities for Kernel Fuzzing Harnesses

## Goal

Reach deep, stateful code paths in a Linux kernel subsystem with a fuzzer, without hand-writing domain-expert C/C++ harnesses — by automatically extracting the syscall-sequence knowledge that already exists in the subsystem's own user-space utilities.

## Why This Works

Kernel subsystems are state machines: meaningful exploration needs well-formed syscall *sequences* obeying temporal and relational constraints (open before ioctl, correct handle types, ordering). Syzlang describes individual syscalls comprehensively but expresses sequences poorly; a C/C++ harness can encode them but demands expert effort. Yet that expertise is already encoded — implicitly — in the user-space utilities shipped with every subsystem (`ip`, subsystem CLIs, daemons). SysWeaver's move is to treat those utilities as a corpus of executable domain knowledge.

## Procedure

1. **Pick a target subsystem** (in-tree or out-of-tree module) and collect its accompanying user-space utilities.
2. **Extract kernel-side manifests** — the interfaces the subsystem actually exposes and expects.
3. **Run LLM-assisted semantic slicing over the utilities** to recover cross-interface workflows: which syscalls appear together, in what order, under what constraints.
4. **Weave the recovered logic with downstream kernel code** to refine a reachability-first harness skeleton into mutation-friendly harnesses (structured enough to reach deep states, loose enough for the fuzzer to perturb).
5. **Fuzz the refined harnesses** and triage findings against the subsystem baseline.

## Validation

Evaluated on diverse Linux subsystems and representative out-of-tree modules: SysWeaver improves code coverage and bug-finding effectiveness over Syzkaller-based baselines and kernel-only harness generation, uncovering **11 previously unknown bugs**.

## Verification Checklist

- Coverage of deep subsystem states rises versus Syzkaller baseline (not just syscall count).
- Recovered sequences preserve temporal constraints (no invalid-ordering noise dominating runs).
- New bugs reproduce on stock kernels with the synthesized harnesses.

## Pitfalls

- Utilities with heavy user-space-only logic slice poorly — semantic slicing quality bounds harness fidelity.
- Reachability-first skeletons can be too rigid; the mutation-friendly refinement step is what keeps fuzzing effective.
- Out-of-tree modules lack upstream test oracles; triage effort shifts accordingly.

## Relevance to Our Domain

For the KB's fuzzing and DevSecOps coverage, SysWeaver demonstrates a reusable pattern — **mine existing code for domain knowledge instead of asking experts or LLMs to invent it**. It also shows LLM-assisted analysis used narrowly (semantic slicing over a bounded utility corpus) rather than open-ended code generation, which is why it outperforms kernel-only harness generation.

## References

- Paper: https://arxiv.org/abs/2612.27584
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.27584?fields=title,citationCount,year
- Related: Syzkaller/Syzlang documentation; KB notes in `how-to/securityprivacy/fuzzing/`

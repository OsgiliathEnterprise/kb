---
title: 'SysAudit: From LLM Reasoning to Verified Behavior: Execution-Grounded Specification
  Induction for Compatibility Auditing'
diataxis: How-to Guide
domain: software-development
topic: ai-assisted-development
source: 'arXiv: SysAudit: From LLM Reasoning to Verified Behavior: Execution-Grounded
  Specification (arXiv:2612.12648)'
source_url: https://arxiv.org/abs/2612.12648
date: 2026-12-10
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- how-to
---
# SysAudit: From LLM Reasoning to Verified Behavior: Execution-Grounded Specification Induction for Compatibility Auditing

## Overview

SysAudit is an LLM-agent framework for **compatibility auditing**: checking whether a reimplementation (here, Asterinas, a memory-safe Linux-compatible OS) actually behaves like the system it claims to be compatible with. Its core discipline is turning every LLM claim into a **falsifiable proposition** — a precondition plus an expected observable outcome — and refusing to report a divergence unless executable probes reproduce it on both systems. On all 239 syscalls implemented by Asterinas, it found **18 developer-confirmed compatibility bugs** where direct LLM auditing found 12, Syzkaller found 8, and each syscall test suite found at most 4.

## Problem Statement

When behavioural requirements are implicit (encoded in a test suite or in the reference implementation itself, not in a spec), two failure modes dominate:

- Test suites only assert what individual tests happened to encode — behaviours nobody tested are invisible.
- Direct LLM auditing reasons fluently from docs and source but **hallucinates differences** the two systems don't actually exhibit, because its conclusions aren't checked against execution.

## Procedure (the SysAudit workflow)

1. **Independent specification induction.** For *each* implementation separately, an LLM agent infers a behavioural specification. Every claim is written as a pair: *(condition, expected observable outcome)* — never free-form prose.
2. **Probe generation and refinement.** For each claim, generate executable probes that test the condition on the corresponding system; iteratively refine claims against observed outcomes until each surviving claim is execution-supported.
3. **Schema-aligned diffing.** Align the supported claims of both implementations under a shared schema; candidate divergences are where aligned claims predict different observable outcomes.
4. **Two-gate confirmation.** For each candidate: (a) verify the preconditions actually hold on *both* systems; (b) re-run probes and report a divergence **only if the predicted difference reproduces**. Unreproducible claims are discarded — this is the hallucination filter.

## Key Contribution

- **Execution-grounded specification induction**: falsifiable, probe-verified claims as the intermediate artefact between LLM reasoning and bug reports.
- Demonstrates that the reliability gap between LLM auditing and fuzzing/test suites is a *verification* problem, not a reasoning problem — the same model becomes strictly stronger once its claims must survive probes.
- Evaluation at full compatibility-surface scale: **all 239 Asterinas syscalls**, three independent runs, 18 distinct confirmed bugs (vs 12 / 8 / ≤4 for direct-LLM / Syzkaller / syscall test suites respectively).

## Results

- 18 distinct compatibility bugs, all confirmed by Asterinas developers.
- Outperformed direct LLM auditing (12), Syzkaller (8), and dedicated syscall test suites (≤4) — and found bugs none of them found.
- Authors' framing: "execution-grounded, falsifiable reasoning can make LLM agents more reliable for semantic analysis under implicit behavioral requirements."

## Relevance to Our Domain

The condition/outcome + probe + reproduction-gate pattern generalises far beyond OS compatibility: it is a template for **AI-assisted migration audits** (e.g., re-platforming a service and asserting behavioural parity), API conformance checks, and — critically — for suppressing LLM false positives in any agent-based auditing tool we build or adopt. Pair with KernelSleuth (same-week arXiv paper, `security-privacy/detection/`) which applies the analogous "cheap candidate generator + verified evidence" filter to kernel bugs.

## References

- Paper: https://arxiv.org/abs/2612.12648 — Yuchen Zhang, Yuwei Liu, Yanhao Wang, Minghua Wang, Lin Huang; submitted 8 Dec 2026 (cs.SE), accepted at AAAI 2027
- Related notes: `how-to-kernelsleuth-typestate-llm-kernel-bug-detection.md` (security-privacy/detection); `explanation-agentware-reliability-correctness-to-consistency.md` (this topic)

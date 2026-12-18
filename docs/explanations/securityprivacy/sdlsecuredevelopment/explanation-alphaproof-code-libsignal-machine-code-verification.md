---
title: 'AlphaProof Code: Machine-Code-Level Security Proofs for libsignal (Signal)
  in Lean'
diataxis: Explanation
domain: security-privacy
topic: sdl-secure-development
source: HackerNews
source_url: https://arxiv.org/abs/2612.26424
date: 2026-12-18
keywords:
- knowledge-base
- sdl-secure-development
- security-privacy
- explanations
---
# AlphaProof Code: Machine-Code-Level Security Proofs for libsignal in Lean

## Overview

Google DeepMind (arXiv 2612.26424, Dec 16 2026) introduced **AlphaProof Code**, a multi-agent AI framework for formal specification and verification, and used it to produce the **first security proofs for the unmodified compiled machine code of a widely deployed cryptographic implementation** — `libsignal` (v0.105.4 + SPQR v1.6.0), the reference implementation of the Signal protocol. This is a milestone for formal verification: historically, proving real-world software correct at the machine-code level was prohibitively expensive.

Key scale numbers (arXiv abstract):

- ~**4.0 million lines** of machine-checked Lean proof code
- ~**15,000 lines** of human-vetted, Signal-specific specifications (trusted)
- ~**15,000 lines** of reusable AArch64 (Arm) machine-code semantics formalization
- Target: a stock-`rustc`-built AArch64 executable (`libsignal-cli`, ~**246,000 instructions**) with **zero instruction overrides** and **zero `sorry`s**

> **Note:** the DeepMind project page quotes slightly larger figures (~6.0M proof lines, ~28k trusted spec+semantics lines) — the trusted/untrusted split differs by counting method. The arXiv abstract numbers above are the paper's headline figures.

## The three-stage workflow

![AlphaProof Code workflow](diagram-alphaproof-code-workflow.svg)

1. **Specification writing (human + AI, *trusted*):** a specification-writer agent works with human authors to turn models and security properties from the literature into Lean theorem statements plus every dependent definition (environment and attacker models). Reviewer agents critique drafts; **humans decide what to prove**, resolve ambiguities, and approve the specification. A flaw here weakens the guarantee — Lean cannot catch it.
2. **Compilation + formal semantics:** the *unmodified* Rust library is wrapped in a small CLI harness, compiled with stock `rustc`, and the resulting ELF executable is loaded into Lean together with the formal AArch64 semantics (plain loaded memory, 1 GiB budget, 8 MiB stack, fixed `AT_HWCAP`, Rust panics → musl `abort` → `SIGABRT`).
3. **Autonomous proving (AI, *untrusted*):** a team of prover agents writes proofs, assisted by **ProofLib** (an untrusted proof-tool library the agents also build). A **gatekeeper agent** accepts a proof only if **Lean's kernel** checks every step *and* a comparator tool confirms it proves exactly a held-out copy of the specification.

All agents are general-purpose coding agents defined by *skills* (natural-language task documents). Because proofs are machine-checked, **reliability rests on the specification, not on the proving agents**.

## What was proved

23 headline theorems (9 computational + 14 symbolic), using only Lean's three standard axioms (`propext`, `Classical.choice`, `Quot.sound`):

- **Symbolic (Dolev–Yao) model:** 10 security properties of composed PQXDH + SPQR + Triple Ratchet — forward secrecy, post-compromise security, handshake authentication, KCI resistance, session independence, HNDL resistance — plus refinement/preservation theorems lifting them to binary traces.
- **Computational (game-based) model:** confidentiality and authenticity with concrete advantage bounds, gap-DH + XEdDSA unforgeability assumptions, Round-3 **Kyber-1024** decapsulation correctness, harvest-now-decrypt-later resistance against a future quantum attacker.
- **Robustness:** no input (within stated size limits) crashes, hangs, or corrupts stored state — proved once, shared by both models, covering allocator, formatting, I/O and Rust panic paths.

## Specification fidelity testing (the critical methodology)

A proof only guarantees code matches its *specification*, so the team tested whether the specs reject known-bad code:

| Suite | Result |
|---|---|
| 4 historical libsignal CVEs reintroduced (weak-state, small-subgroup, 2× identity-confusion) | All refuted by both models |
| 17 targeted synthetic bugs (skipped auth checks, key leaks, replay, un-erased ratchet keys…) | All refuted |
| Independently written suite of 46 realistic bugs modeled on 15 real 2024–2026 security fixes | Computational spec caught **21/23 triggerable bugs (91%)**, including 9 outside the symbolic model's scope |

A ~dozen over-abstractions in the symbolic spec (e.g., a hardcoded device identifier) were found and tightened during this process. For the computational theorem (whose bound holds trivially if primitives are broken), they additionally built an explicit word-RAM attacker with advantage > 1/4 for the skipped-authentication bug.

## Trust boundaries

Reader must trust: the specification, the AArch64 semantics + Lean model of Linux process execution, closed Lean specs of low-level crypto primitives, the ELF `.symtab` entries for the 6 `SampleNTT` entry points, and the reproducible build scripts. **The Rust compiler and Rust source are NOT trusted** — a compiler bug making the theorems false would break the proofs. Everything else is checked by Lean's small audited kernel.

## Limitations and caveats

- Covers **one-to-one sessions only** — no group messaging, no multi-device state.
- No post-quantum post-compromise security; **timing/side-channel leaks not ruled out**; hardware/OS assumed to behave as specified.
- `SampleNTT` rejection loop: runs hitting a non-terminating SHAKE-128 matrix seed are excused from termination and contribute an explicit seed-divergence term to bounds.
- External caveat (whataifound.org, graded "Claimed"): the Lean development is public, but **no third party has yet rebuilt or audited it**.

## Try it

```bash
git clone https://github.com/google-deepmind/code-verification
# Lean 4 proofs for compiled AArch64 libsignal (symbolic + computational models)
# Project page: https://google-deepmind.github.io/code-verification/
lake build   # default build proves the spec-level theorems
# CliElfLib target proves binary refinement against the ELF executable
```

## Related notes

- [REBuke: Mission-Scoped Runtime Monitoring for Agents](../aiagentsecurity/explanation-rebuke-mission-scoped-runtime-monitoring.md) — runtime containment vs. proof-time guarantees for agent-written code
- AI-generated proofs invert the trust model: the *specification* becomes the single point of failure, shifting human effort from proving to spec-review — relevant to AI-assisted secure development practice.

## References

- [arXiv 2612.26424 — Formally Verifying Signal's Security at the Machine-Code Level](https://arxiv.org/abs/2612.26424)
- [google-deepmind/code-verification — Lean proofs repository](https://github.com/google-deepmind/code-verification)
- [AlphaProof Code project page](https://google-deepmind.github.io/code-verification/)
- [whataifound.org — independent claim grading](https://whataifound.org/finding/2026-11-10-alphaproof-code-libsignal)

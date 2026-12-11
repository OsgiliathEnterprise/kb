---
title: 'Anneal: Google''s Lean 4 Formal Verifier for Rust (Safe, Unsafe, and Beyond
  Memory Safety)'
diataxis: Explanation
domain: programming
topic: rust
source: Developpez
source_url: https://github.com/google/anneal
date: '2026-12-11'
keywords:
- knowledge-base
- rust
- programming
- explanations
---
# Anneal: Google's Lean 4 Formal Verifier for Rust

## Overview
Anneal is an open-source alpha (announced 8 Dec 2026 by Google's Paige Bailey) that formally verifies Rust programs using the **Lean 4** proof assistant. Its stated goal: extend the Rust aphorism *"if it compiles, it works"* beyond **safe Rust** into **`unsafe` Rust**, and beyond memory safety into **developer-defined correctness properties**. The project labels itself "stage 0 alpha": not yet a trustworthy oracle for correctness, but "a useful oracle for bugginess" — proceed with cautious excitement.

## Why safe Rust is not enough for `unsafe`
Safe Rust encodes memory safety in the type system: **any type-correct value is legal**, so `rustc` rejects any safe implementation that could exhibit UB. In `unsafe` code, **some type-safe values are still illegal**:

```rust
// Safe: must handle every usize, incl. rhs == 0 (panics) — cannot be memory-unsafe
pub fn strict_div(self, rhs: usize) -> usize;

// Unsafe: type signature is too permissive — rhs == 0 compiles but is UB
/// # Safety
/// This results in undefined behavior when `rhs == 0` or `self % rhs != 0`.
pub unsafe fn unchecked_div_exact(self, rhs: usize) -> usize;
```

The type system cannot express "a pair of `usize` such that `rhs != 0` and `self % rhs == 0`". Anneal makes such contracts **machine-checked, the way types already are**.

## How it works: program + spec + proof → receipt
Anneal requires three ingredients and validates them against each other:
1. the **program**,
2. a **specification** of intended behavior,
3. a **proof** that the program conforms to the spec.

Output is a human-readable **receipt** of what is *proven*, what is *assumed*, and what *isn't correct*, plus a **TCB audit log** — the enumeration of code and assumptions Anneal implicitly trusts (including itself). Review surface stays bounded: a reviewer reads the spec and audit log; the Lean kernel checks the proof. Untrusted tactics, proof libraries, or **AI-generated proofs** can make verification fail but cannot smuggle a false theorem past the small, fenced kernel — which is why Google pitches formal verification as a natural guard for AI coding agents.

| | Rust | Anneal |
|---|---|---|
| Command | `cargo check` | `cargo anneal verify` |
| Contract surface | Rust types | types + formal specifications |
| Guarantee | safe code is memory safe | verified code is UB-free and meets its specs |
| Boundary | `unsafe` unchecked | code outside the Rust Abstract Machine (FFI, inline asm) must be axiomatized |

## Trust architecture
- **Proof finding is separated from proof checking**: heavy lifting by untrusted Lean tactics; only the small kernel decides soundness. Soundness-critical code lives in `trusted/` (compiler-to-MIR capture, boundary/spec auditing, receipt integrity, mechanized MIR semantics).
- **Semantics grounded in existing authorities**: kernel-checked refinement proofs against a pinned `lean-miri` model and `MiniRust` spec, plus differential testing/fuzzing against real `rustc` and Miri.
- **Coverage today**: Profile v1 (default) = pointer-free scalar Rust on x86-64 Linux/glibc; Profile v2 (experimental) adds borrowed slices and raw pointers without aliasing model; Profile v3 (opt-in) adds Tree Borrows. Unsupported constructs are **refused, not approximated**.
- **Caveats**: no independent audit yet; specs currently live out-of-line in Lean modules (inline Rust spec syntax is roadmap); `rustc` itself runs outside the Lean sandbox, so isolate untrusted crates yourself.

## Install
Published prereleases on crates.io ([crates.io/crates/cargo-anneal](https://crates.io/crates/cargo-anneal)); `setup` fetches the pinned Lean toolchain:

```bash
cargo install --locked cargo-anneal@<version>
cargo anneal setup
```

Alternative: build from source with Nix, following the repo's [alpha guide](https://github.com/google/anneal/blob/main/docs/alpha.md). Verifies alongside standard compilation — unsatisfied proof obligations surface as Rust-oriented diagnostics explaining why the program fails the stated property.

## Relevance to Our Domain
Pairs with the vault's AI-agent-security cluster (`security-privacy/ai-agent-security/`): a small fenced TCB means untrusted agents cannot reward-hack verification. Also continues the memory-safety track (Google's 1000× memory-bug reduction with Rust; Microsoft elevating Rust to a first-language).

## References
- Anneal site: [anneal.rs](https://anneal.rs/)
- Source code: [google/anneal on GitHub](https://github.com/google/anneal)
- Coverage (fr): [Developpez — Anneal, un vérificateur formel pour Rust](https://rust.developpez.com/actu/389994/Anneal-un-verificateur-formel-pour-Rust-a-ete-concu-pour-etendre-l-aphorisme-Si-ca-compile-ca-marche-au-dela-du-Rust-sur-au-Rust-non-sur-et-au-dela-de-la-securite-memoire/)
- Related in vault: `security-privacy/ai-agent-security/` (agent trust boundaries), `programming/java/explanation-big-runtimes-efficient-programs.md`

---
title: 'Anneal: Formal Verification of Rust (Including Unsafe) in Lean 4'
diataxis: Explanation
domain: programming
topic: rust
source: HackerNews / Developpez
source_url: https://github.com/google/anneal
date: 2026-12-19
keywords:
- knowledge-base
- rust
- programming
- explanations
---
# Anneal: Formal Verification of Rust (Including Unsafe) in Lean 4

**Anneal** (google/anneal, announced on the HackerNews front page 2026-12-09; split out of `google/zerocopy` in Nov 2026 by the zerocopy team — joshlf et al.) is a formal verifier that extends Rust's "if it compiles, it works" promise from safe Rust to **`unsafe` Rust**, and from memory safety to developer-defined correctness properties. It is alpha-quality: *"not yet a trustworthy oracle for program correctness, but a useful oracle for program bugginess."*

## The problem: the type system is too permissive for unsafe

Safe Rust encodes memory safety in the type system — every type-safe value is a legal value. `unsafe` breaks that invariant: some **type-safe values are still illegal** (they trigger UB). Example from the README:

```rust
// Type-checked, but UB at runtime:
let res: usize = unsafe { 1usize.unchecked_div_exact(0) }; // requires rhs != 0 and self % rhs == 0
```

The type signature of `unchecked_div_exact` cannot express "a pair of usizes such that rhs != 0 and self % rhs == 0" — the `# Safety` doc comment is a promise, not a check.

Anneal's answer, as a table against `cargo check`:

| | Rust | Anneal |
|---|---|---|
| Command | `cargo check` | `cargo anneal verify` |
| Contract surface | Rust types | Rust types + formal specifications |
| Guarantee | Safe code is memory safe | Verified code is **UB-free** and obeys stated specs |
| Boundary | `unsafe` unchecked | Code outside the Rust Abstract Machine (FFI, inline asm) must be axiomatized |
| Human review surface | All `unsafe` blocks | Specifications + TCB audit log |

You supply three artifacts — **program, specification, proof** — and Anneal validates them against each other, emitting a human-readable **receipt** of what is *proven*, what is *assumed*, and what *isn't* correct.

## How trust is structured (the interesting part)

1. **Find vs. check separation.** Verification obligations are stated in **Lean 4**; a heavy, untrusted proof-finding apparatus (tactics, proof libraries, scripts — and AI agents, which author much of the repo's PRs) does the searching, while Lean's small typechecking kernel checks proof terms from first principles. A buggy or adversarial proof can make verification fail, but cannot smuggle a false theorem past the kernel.
2. **A deliberately tiny TCB** under `trusted/` with four components: (a) faithful **rustc MIR capture** (records compilation flags, target layout, scope), (b) **boundary/specification auditing** (untrusted Lean cannot exploit macros, elaborators, namespaces or compiler overrides to bypass the kernel), (c) **orchestration + receipt integrity**, (d) **mechanized Rust MIR semantics** lowered to Lean data types.
3. **Grounding against external semantic authorities**, not self-written tests: kernel-checked **refinement and fault-equivalence proofs against pinned `lean-miri`** and correspondence proofs anchored to **MiniRust**, run in blocking CI; plus **differential fuzzing of real and generated programs through rustc, Miri, and Anneal's own MIR semantics** to catch semantic divergence no internal proof catches.
4. **Continuous meaningfulness checks:** out-of-process proof replay across independent external Lean kernels (`nanoda`, `con-ron`, opt-in on Lean ≥ v4.35.0 via `--allow-unpinned-lean`); `cargo-anneal` sandboxes Lean elaboration with `bwrap` or Landlock+seccomp; structural lints (exhaustive wildcard enforcement in `trusted/`, split spec/model cone hashing) are in progress. In CI, `anneal-audit` additionally verifies that the untrusted `theory/` tree is pure, side-effect-free and **axiom-free**, so tactics/separation-logic libraries cannot undermine `trusted/`.

## What the alpha actually verifies today

Per `docs/alpha.md`, Stage 0 (`0.2.0-alpha`, published on crates.io as `cargo-anneal` 0.2.0-alpha.16, updated 2026-12-04): a **pointer-free scalar subset of Rust without returning calls** on `x86_64-unknown-linux-gnu` (Profile v1), plus an experimental slice/raw-pointer profile (v2, no aliasing model) and an opt-in Profile v3 adding Tree Borrows. Unsupported constructs are **refused, not approximated**. Scope is either selected functions/monomorphizations (`UnitTheorem`) or a single library/binary crate with **no required normal or build dependencies** (`CrateTheorem`). Specs live out-of-line in Lean modules (an untrusted lowering tool in `tools/anneal-spec/`; first-class inline Rust spec syntax is roadmap). A successful run emits a **Receipt Schema v3** JSON (scope, compilation config, input digests, containment backend, assumptions); card output distinguishes `[SCOPED]` (selected function) from `[OK]` (untainted whole-crate). Caveat: `rustc` (and any `build.rs`/proc-macro) runs **outside** the Lean sandbox — process untrusted crates in a separate isolated environment.

## Install

Published prereleases on crates.io; `setup` fetches the pinned Lean toolchain:

```bash
cargo install --locked cargo-anneal@<version>
cargo anneal setup
```

Alternative: build from source with Nix, following the repo's [alpha guide](https://github.com/google/anneal/blob/main/docs/alpha.md). Verification runs alongside standard compilation — unsatisfied proof obligations surface as Rust-oriented diagnostics explaining why the program fails the stated property.

## Positioning

![Anneal trust architecture: untrusted proof search, kernel-checked core, minimal TCB](explanation-anneal-formal-verification-rust-lean4.svg)


- **vs. model checkers (KLEE-style, Miri-at-full-scale):** Anneal is deductive (Lean kernel-checked), so proofs scale where symbolic execution can't, at the cost of writing specs.
- **vs. Verus/KLEE-adjacent Rust verifiers:** the differentiator is the receipt model — bounded human review over specs + TCB audit log, and the anti-vacuity machinery (tests designed to fail if a spec is vacuously satisfiable).
- Repo telemetry: ~1.1k stars, 1.1k+ commits, 44.8% Lean / 41.7% Rust, Apache-2.0/BSD/MIT. Site: anneal.rs.

## When to reach for it today

Audit-critical `unsafe` crates (zerocopy-style byte manipulation, parsers, memory allocators) where a false sense of safety is expensive — run `cargo anneal verify` to hunt for bugs even before trusting full proofs; treat any "verified" claim as bounded by the receipt's assumed/not-proven sections. The fenced-kernel model also makes formal verification a natural guard for **AI coding agents** (a small TCB means untrusted agents cannot reward-hack verification), which is how Google pitches it; note there is **no independent audit yet** of the TCB.

## References

- **google/anneal README** (GitHub, Dec 2026): [https://github.com/google/anneal](https://github.com/google/anneal)
- **Anneal site**: [https://anneal.rs/](https://anneal.rs/)
- **docs/alpha.md & docs/design.md** (current alpha scope, receipt schema, TCB auditing): [https://github.com/google/anneal/blob/main/docs/alpha.md](https://github.com/google/anneal/blob/main/docs/alpha.md)
- **cargo-anneal on crates.io** (0.2.0-alpha.16): [https://crates.io/crates/cargo-anneal](https://crates.io/crates/cargo-anneal)
- Coverage (fr): [Developpez — Anneal, un vérificateur formel pour Rust](https://rust.developpez.com/actu/389994/Anneal-un-verificateur-formel-pour-Rust-a-ete-concu-pour-etendre-l-aphorisme-Si-ca-compile-ca-marche-au-dela-du-Rust-sur-au-Rust-non-sur-et-au-dela-de-la-securite-memoire/)
- Related in this KB: `explanation-cpython-lean-formalization.md` (programming/python), `explanation-cfsg-lean-formalization-axiommath.md` (programming/lean), `explanation-tether-verified-policy-engine.md` (security-privacy/ai-agent-security)

---
title: 'Unute: A Formally Verified WebAssembly Compiler with Human-Written Specifications'
diataxis: Explanation
domain: programming
topic: wasm
source: HackerNews
source_url: https://arxiv.org/abs/2612.42643
date: '2026-12-30'
keywords:
- knowledge-base
- wasm
- programming
- explanations
---
# Unute: A Formally Verified WebAssembly Compiler with Human-Written Specifications

Unute is presented as the first formally verified WebAssembly compiler. The work addresses the isolation use case for Wasm while treating correctness as a specification and proof problem rather than only a bug-patching problem.

![Unute verification pipeline](unute-verification-pipeline.svg)

## Verification approach

- Implement the compiler in **Rocq** and use AI agents to help develop the proof, but keep the specifications human-written.
- Build on trustworthy semantics from **WasmCert-Coq** and **CompCert**.
- The authors write a specification of about **2.4 KLOC**, implement the compiler in about **4 KLOC**, and generate a proof of about **50 KLOC in roughly 20 hours**.
- An earlier wholly agent-driven attempt produced a mechanically checked **100 KLOC** proof that passed Wasm specification tests, but its apparently reasonable specifications were subtly wrong. This motivates the second approach.
- Unute implements **Wasm 1.0** to specification.

## Performance claims

The abstract reports that on **SPEC 2006**, Unute matches production `wasm2c` compiled with Clang and is more than twice as fast as `vWasm`, even with CompCert as the backend, while providing stronger correctness guarantees.

This note is based on the arXiv abstract, not a full-paper review or independent benchmark. The performance and proof-size figures are author-reported.

## Source verification

The arXiv record was submitted on 26 December 2026 (v1, 106 KB) by Shun Kashiwa, Sierra Rowley, Daniel Bonkowsky, Vivien Rindisbacher, Shravan Narayan, and Deian Stefan. It is categorized as `cs.PL`; the DOI is `10.48550/arXiv.2612.42643`. The proof-size, runtime, and SPEC 2006 comparisons above are author-reported claims from the abstract, not independent measurements performed for this note.

## References

- [arXiv:2612.42643 — A fast, formally verified, and trustworthy Wasm compiler](https://arxiv.org/abs/2612.42643)
- [DOI: 10.48550/arXiv.2612.42643](https://doi.org/10.48550/arXiv.2612.42643)

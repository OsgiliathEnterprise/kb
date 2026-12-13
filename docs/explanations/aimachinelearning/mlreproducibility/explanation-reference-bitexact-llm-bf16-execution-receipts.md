---
title: 'BitExact LLM: Cross-Hardware Bit-Identical BF16 Inference with Cryptographic
  Execution Receipts'
diataxis: Explanation
domain: ai-machine-learning
topic: ml-reproducibility
source: 'arXiv: BitExact LLM: Cross-Hardware Bit-Identical BF16 Inference with Cryptographic
  (arXiv:2612.14014)'
source_url: https://arxiv.org/abs/2612.14014
date: 2026-12-10
keywords:
- knowledge-base
- ml-reproducibility
- ai-machine-learning
- explanations
---
# BitExact LLM: Cross-Hardware Bit-Identical BF16 Inference with Cryptographic Execution Receipts

## Overview
Standard LLM inference drifts when batch size, KV-cache layout, kernel choice, or hardware change — because IEEE-754 floating-point addition is non-associative. Even batch-invariant FP kernels pin reduction schedules only *within* one GPU family. BitExact LLM makes cross-hardware reproducibility an explicit, auditable **contract**: it re-executes BF16 transformer inference in exact integer arithmetic and issues cryptographic receipts proving what was computed.

## Technique Specification
| Component | Detail |
|---|---|
| Weight decomposition | Unmodified BF16 weights split bit-for-bit into **3 signed int8 limbs + sparse residual** |
| Arithmetic | Linear projections + transformer nonlinearities run as overflow-checked **fixed-point / integer** ops |
| Sampling | Deterministic integer **Gumbel-max** rule (no FP RNG drift) |
| Receipt | `bitexact.receipt.v1`: compact **~2.5–3.7 KB**, float-free attestation; optional **Ed25519 signature** over an RFC 6962 SHA-256 Merkle root of per-token int64 logit digests |
| Dispute protocol | `bitexact.trace.v1` layer commitments; **O(log L)** interactive bisection depth; **O(1)** single-layer dispute replay given a committed int64 witness |
| Ledger | SHA-256 hash-chained SQLite **WORM** ledger |

## Verified Properties
- Checkpoints tested (7 public BF16): Llama-3.2-1B, Llama-3.1-8B, Qwen2.5-1.5B/7B-Instruct, Qwen3-1.7B/4B-Instruct-2507/8B.
- BF16 weights reconstructed **bit-for-bit**.
- **0-bit logit and token divergence** across H100 Triton, H100 cuBLAS, and x86_64 CPU verification.
- Mean logit error **137×–5,015× closer to FP32** than standard BF16; **100.0% top-1 agreement**.
- Eager decode throughput: **2.57–7.14 tok/s on H100** (plus historical vLLM-plugin measurements); formal Amdahl lower bounds reported for limb reduction.

## When to Use This Pattern
Audit-grade reproducibility where a third party must verify *exactly* what a model output was and on what arithmetic path: regulated decisions, evidence chains, model-behavior attestation, cross-provider output equivalence. The cost is throughput — this is a verification engine, not a serving fast path. Complements (not replaces) runtime inference stacks; code is open source.

## See Also
- [[explanation-certisum-mxfp4-bitwise-training]] — bitwise-identical MXFP4 *training* across platforms (same repo topic, training side)

## References
- Paper: https://arxiv.org/abs/2612.14014 (cs.LG, cs.CR, cs.DC; 9 pages, 2 figures, 2 tables) — Yu Mao (sole author); submitted 2026-12-08 (v1). All claims cross-checked against the arXiv abstract.
- Code: https://github.com/mynotwo/bitexact-llm
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.14014

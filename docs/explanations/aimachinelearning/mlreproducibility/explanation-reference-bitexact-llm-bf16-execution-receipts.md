---
title: 'BitExact LLM: Cross-Hardware Bit-Identical BF16 Inference with Cryptographic
  Execution Receipts'
diataxis: Explanation
domain: ai-machine-learning
topic: ml-reproducibility
source: 'arXiv: BitExact LLM: Cross-Hardware Bit-Identical BF16 Inference with Cryptographic
  (arXiv:2612.14014)'
source_url: https://arxiv.org/abs/2612.14014
date: 2026-12-16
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

## Scope Boundaries & Deployment Caveats (from paper §5)
- **Supported surface:** single-GPU 1B–8B Llama/Qwen2.5/Qwen3 checkpoints, ≤4,096 positions (2,048 in standalone int8), NVIDIA sm_89/sm_90 + CPU. **Not supported:** sm_70 (V100 — Triton 3.0 TTGIR compile failure), Apple MPS, multi-GPU tensor parallelism, MoE/70B models. Constants artifact costs ~3 bytes per BF16 weight (~4.8 GB for a 1B model).
- **Unchecked bounds:** runtime flags catch output overflow (|y| &lt; 2^62) and shift losses on o_proj/down_proj/LM head, but five invariants (e.g., K ≤ 52,593 per linear, sparse residual count r &lt; 2,048) rely on validated model geometries rather than runtime assertions — feed an unusual architecture and overflow may slip through silently.
- **Security-relevant defaults:** Ed25519 receipt signatures and ledger signatures are **opt-in** (`require_signature=True` / `expected_pubkey_hex`), and legacy `.pt` pickle constants loading is enabled unless `allow_legacy_pickle=False` — for untrusted inputs, set both explicitly. Cross-device identity depends on a shared `constants_sha256`; regenerating constants on untested hosts (e.g., ARM) requires digest verification.
- **Zero-torch verification:** receipt schema, Merkle root, Ed25519 signature, and ledger-chain checks need no PyTorch/GPU (`cryptography` only); full execution verification replays all tokens in one teacher-forced prefill pass (`/v1/verify`) and returns typed verdicts (INVALID_SIGNATURE, CONSTANTS_MISMATCH, LOGITS_MISMATCH, TOKEN_MISMATCH, OVERFLOW_DETECTED…).
- **Compliance ledger:** `bitexact serve --ledger` exports bundles for regulatory profiles **eu-ai-act-art12, sr-26-2, hipaa, general**, and can chain multi-step agent turns via `session_id` / `parent_receipt_hash`.
- **Caveat on "proof":** community review (Vector, M. Kristiansen) notes digest/signature checks verify *record consistency*, not full execution correctness — an auditor must decide which execution claims the receipt actually supports. The author's blog distinguishes current main results from historical vLLM/H800/M4 measurements at pinned commit `a030ba7`.

## See Also
- [[explanation-certisum-mxfp4-bitwise-training]] — bitwise-identical MXFP4 *training* across platforms (same repo topic, training side)

## References
- Paper: https://arxiv.org/abs/2612.14014 (cs.LG, cs.CR, cs.DC; 9 pages, 2 figures, 2 tables) — Yu Mao (sole author); submitted 2026-12-08 (v1). All claims cross-checked against the arXiv abstract.
- Full HTML: https://arxiv.org/html/2612.14014
- Code: https://github.com/mynotwo/bitexact-llm
- Author blog (implementation-update notes): https://mynotwo.github.io/blog/bitexact-inference/
- Independent skeptical review: https://vector.madskristiansen.com/articles/bitexact-llm-reports-matching-h100-and-cpu-results-with-integer-inference-34561
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.14014

---
title: End-to-End Hardware Acceleration of GKR-Based Zero-Knowledge Proofs for Verifiable
  Inference
diataxis: Explanation
domain: security-privacy
topic: model-provenance
source: 'arXiv: End-to-End Hardware Acceleration of GKR-Based Zero-Knowledge Proofs
  for Verifiable (arXiv:2612.11503)'
source_url: https://arxiv.org/abs/2612.11503
date: 2026-12-07
keywords:
- knowledge-base
- model-provenance
- security-privacy
- explanations
---
# zkInf: End-to-End Hardware Acceleration of GKR-Based ZKPs for Verifiable Inference

*Jianqiao Mo, Alhad Daftardar, Gaurav Kuwar, Benedikt Bünz, Brandon Reagen. arXiv:2612.11503 (cs.AR; cs.CR), submitted 2026-12-07.*

## Overview
zkInf is a hardware–software co-design that accelerates GKR/SumCheck-based zero-knowledge proving of ML inference end to end, attacking the bottleneck prior accelerators left on the CPU: on-the-fly construction of challenge-dependent multilinear-extension (MLE) tables.

## Problem Statement
ZKPs let a prover demonstrate inference over private model weights, but proving is orders of magnitude slower than inference. Existing SumCheck accelerators assume input tables are fixed before proving begins. In GKR proving, key MLE tables combine circuit data with *fresh verifier challenges* and must be built during proving; keeping that construction on the CPU caps total proof-system speedup at 2–3× even with an accelerated SumCheck core.

## Architecture Specification
| Property | Value |
|---|---|
| Chip area | 199 mm² (cycle-accurate simulation) |
| Table handling | MLE tables built **on chip** for any GKR circuit |
| Integration | All inference-proving subprotocols on one unified architecture |
| Bottleneck addressed | Off-chip traffic: 256-bit challenges expand low-precision model data into wide field elements |
| Compiler strategy | Access patterns are fixed by the circuit ⇒ per-layer, per-part decision: generate on chip / keep on chip for reuse / stream from memory |
| Traffic reduction | >80% fewer off-chip reads; ~2× faster GKR table construction |

## Performance
- Workloads: CNNs through 13B-parameter transformers.
- End-to-end proving speedup: **>1,000× vs a CPU prover**.
- Example: largest model workload proves in ≈1 second vs >20 minutes on CPU.

## When to Use This Note
Lookup for sizing verifiable-inference infrastructure: expected proving latency for GKR-based systems, the specific role of MLE-table construction in the proving pipeline, and the bandwidth-bound nature of challenge-dependent table generation.

## Relevance to Our Domain
Verifiable inference is a core model-provenance mechanism (prove output correctness without exposing weights). zkInf shifts proving from "impractical" (20+ min) to "practical" (~1 s) territory for 13B-class transformers, changing the trade-off calculus for deploying ZK attestation in serving stacks.

## Design Details (enriched 2026-12-09)
Reference "Design A" (199 mm², targets 2 TB/s HBM3): 32 MSM PEs, 16 SumCheck PEs (2 extension engines + 4 product lanes each), Tree-and-Dot-Prod unit with 2⁸-scale modular multiplication, 13.2 MB SRAM. Area budget is dominated by cryptography, not the SumCheck core: MSM unit 82.7 mm², HBM3 PHYs 59.2 mm², full proof system only 36.6 mm² (~98.6 W avg).
- Bandwidth sensitivity (GPT2-Small, Pareto-optimal per bandwidth): 402× / 762× / 1241× end-to-end vs CPU at 512 / 1024 / 2048 GB/s.
- CPU time split: MLE-table preparation is 30–49% of proof-system time — this is the portion zkInf offloads; the compiler adds ~20% whole-proof speedup (up to 96% on CNNs, where no range/Matmul proofs dilute it).
- Commit-and-open (Hyrax/MSM) now sets the floor: 25–39% of Design A's runtime; authors' suggested next step is replacing EC commitments with hash/Merkle-based schemes.
- Latency regime: a 30-token GPT2-Small proof takes 33.6 ms on zkInf vs ~5 ms inference on an RTX 3090 (~7×) — proofs move from offline artifact to per-request auditing feature.
- Hidden-size gotcha: models whose hidden dims aren't powers of two (GPT2-Large/XL, OPT-13B: 1280/1600/5120) get weight matrices padded, dipping Matmul speedup.

## Related Work
- **zkGPT** (Qu et al., 2025): prior CPU GKR prover baseline for LLMs; zkInf compares on BLS12-381 vs zkGPT's BN254.
- **MTU** (arXiv:2507.16793): multifunction Tree Unit exploiting the shared tree pattern in SumCheck/other ZKP kernels.
- **PipeSC** (IACR ePrint 2026/691): pipelined ASIC SumCheck accelerator with an Equality-MLE generation module — same MLE-table pain point, protocol-level rather than end-to-end.
- **Infrastructure for Verifiable AI** (arXiv:2611.17042): four-layer cost framework (workloads → proof systems → kernels → hardware); notes most ZKP-accelerator literature never evaluates AI-scale witnesses.

## References
- Paper: https://arxiv.org/abs/2612.11503
- Full text: https://arxiv.org/html/2612.11503
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.11503

---
title: "Black-Box Parameter Recovery of Multilayer Transformers in FP16 — Weight-Theft Attack on Pythia-14M"
diataxis: Explanation
domain: Security & Privacy
topic: Model Provenance
source: "arXiv"
source_url: "https://arxiv.org/abs/2612.28787"
arxiv_id: "2612.28787"
date: 2026-12-20
keywords:
- knowledge-base
- Model Provenance
- Security & Privacy
- explanations
- model extraction
- weight extraction
- transformer security
- FP16
visibility: public
---

# Black-Box Parameter Recovery of Multilayer Transformers in FP16

## Overview
This paper presents a practical weight-theft attack that reconstructs the internal parameters of a 14 M-parameter decoder-only transformer (Pythia-14M) using **only black-box logit access** to its final layer, in full FP16. It closes the gap between prior "full-parameter" extraction claims — which all leaked auxiliary heads — and the realistic adversarial setting where an attacker sees just one logits-permissioned output and nothing else (no attention maps, no hidden states, no embeddings, no gradients).

## Problem Statement
Logit-based model-extraction attacks have historically produced *functional* replicas (distillation) rather than *structural* clones. Claims of exact parameter recovery previously relied on side-channel access: attention distributions from auxiliary heads, multiple permissioned outputs, or full weight matrices. No prior attack achieved full-parameter reconstruction of a multilayer transformer relying solely on final-layer logits, and none targeted FP16, the dominant format for production inference.

## Key Contribution
- First black-box attack recovering **all internal parameters** of a real multilayer decoder-only transformer from final-layer logits alone.
- Targets Pythia-14M (6 layers, width 512, FP16), explicitly avoiding side-channels, backdoors, and auxiliary-head exploitation.
- Employs an **alternating least-squares (ALS)** optimization to recover the two key bilinear sub-operations per layer, decomposing each block into tractable linear regressions.
- Structural recovery results: **75–82 %** mean relative accuracy on layer-normalization parameters and up to **65 %** token-level top-1 accuracy versus the original logits.
- Functional fidelity: the extracted replica matches the original model's **pass@1 accuracy**, i.e., the clone is usable as a drop-in replacement.

## Technical Approach
The attack treats each transformer block as a composition of bilinear maps that can be isolated and estimated sequentially. ALS alternates between holding one factor fixed and solving a linear least-squares problem for the other, exploiting the fact that logits remain a deterministic, differentiable function of every internal weight. FP16 quantization noise is small enough (relative precision ~10⁻³) not to destroy the linear identifiability that ALS relies on. The staged approach — first normalization parameters, then bilinear factors — mirrors how prior white-box structure-recovery work proceeds, but the entire information budget here is the observable logits vector per query.

## Results
| Metric | Value |
|---|---|
| Target | Pythia-14M (6 layers, d=512, FP16) |
| Access model | Black-box, final-layer logits only |
| LayerNorm recovery | 75–82 % mean relative accuracy |
| Token-level top-1 vs original | up to 65 % |
| Functional pass@1 | matches original |

## Relevance to Our Domain
- **Model-extraction defense**: KB notes on extraction defenses (e.g., token-budget limits, logit perturbation) assume functional extraction is the ceiling. This paper shows *structural* extraction is feasible in a realistic API threat model, raising the stakes for output-level protections.
- **Model provenance / IP**: exact replica capability strengthens the case for watermarking and fingerprinting (see ZK Bind note in this same topic) — a cloned model with recovered parameters may still carry detectable provenance signals.
- **Serving policy**: providers exposing raw FP16 logits should treat logit depth as an attack surface; truncating to top-k tokens or perturbing logits directly impacts this attack's linear identifiability.

## References
- Paper: https://arxiv.org/abs/2612.28787
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.28787 (verified 2026-12-20, indexed, citationCount 0 — 3 days post-submission)
- Related in KB: `explanations/securityprivacy/modelprovenance/explanation-zk-bind-zero-knowledge-llm-watermarking.md`

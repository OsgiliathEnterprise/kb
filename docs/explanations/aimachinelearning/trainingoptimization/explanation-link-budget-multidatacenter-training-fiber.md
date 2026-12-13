---
title: 'A Link Budget for Learning: What Multi Datacenter Training Needs from Long
  Haul Fiber'
diataxis: Explanation
domain: ai-machine-learning
topic: training-optimization
source: 'arXiv: A Link Budget for Learning: What Multi Datacenter Training Needs from
  Long (arXiv:2611.39038)'
source_url: https://arxiv.org/abs/2611.39038
date: 2026-12-02
keywords:
- knowledge-base
- training-optimization
- ai-machine-learning
- explanations
---
# A Link Budget for Learning: What Multi Datacenter Training Needs from Long Haul Fiber

## Overview
Pranav Reddy (submitted 2026-11-28) asks a concrete infrastructure question: when you train one model across multiple datacenters with DiLoCo-style methods — where each synchronization ships a **model-sized update** over long-haul fiber — what do the optical links actually need to deliver? Optical carriers are engineered for error-free bits at 99.999% availability; this paper measures whether training needs that, and expresses the answer in the native units of telecom: the **link budget**.

## Problem Statement
Multi-datacenter training (e.g., DiLoCo) moves model-sized updates between sites on every synchronization round. The inter-site links are long-haul fiber with telecom-grade SLAs (99.999% availability, essentially error-free). But is that engineering target what *learning* requires? If training tolerates lossy or occasionally-down links, you can trade fidelity/availability for bandwidth — and bandwidth is the scarce resource at 1000 km.

## Method
Train through a **simulated coherent optical link** (all results are simulation-based), then state the training requirement in link-budget terms: how many bits per value the update needs, and how often the link may be down without harming convergence.

## Results
| Measurement | Finding |
|-------------|---------|
| Update fidelity needed (small task to convergence, 8 seeds) | **17 dB** ≈ **5 bits per value** — far below the 16-bit precision normally sent |
| Tolerated link downtime | Link may be **down for 2% of rounds** without measurable harm |
| Bandwidth effect at 1000 km | Sending 5 bits instead of 16 raises the update rate per wavelength by **×3.0**; relaxing availability adds another **+6%** |
| Shannon bound comparison | The theoretical bound for the same need is 2.8× higher still — there is headroom beyond what was measured |
| Unequal error protection (UEP) | Carries *fewer* updates than a shorter code on a standard link — not automatically better |
| 70M-parameter LM run | Early training tolerates a **1-bit code**, but a bit-error rate of 10⁻⁶ on the scale bits **ends the run** — sensitivity is phase-dependent and parameter-specific |

## Why This Matters for Training Infrastructure
- **Precision is the knob**: multi-datacenter syncs don't need full fp16/bf16 fidelity; ~5 bits/value suffices for convergence on the tested task, tripling effective update bandwidth per wavelength.
- **Availability SLAs can be relaxed**: 99.999% is over-engineered for this traffic class; 2% downtime tolerance converts directly into more usable capacity.
- **Sensitivity is not uniform across training**: a single run showed early phases surviving 1-bit codes while scale-bit errors at 10⁻⁶ BER were fatal — link design should be phase-aware, and error protection should target the most sensitive parameters (with the caveat that UEP didn't beat a shorter standard code in their setup).
- The "link budget for learning" framing gives ML infra teams a common language with optical carriers: state training needs in dB/bits/availability instead of abstract requirements.

## Relevance to Our Domain
Sits at the intersection of distributed training (DiLoCo) and physical network design — useful when planning multi-site training or deciding whether geo-distributed parameter servers are worth the fiber cost. Complements the SPICE sparse-parameter gossip pretraining note in this topic (different mechanism, same question: how much cross-site communication does training actually need?).

## References
- Paper: https://arxiv.org/abs/2611.39038
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.39038
- DiLoCo background: "Distributed Low-Communication Complexity Optimizers" (NeurIPS 2023)

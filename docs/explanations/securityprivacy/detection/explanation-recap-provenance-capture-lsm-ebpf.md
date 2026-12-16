---
title: RECAP — Why Provenance Capture Needs Both LSM Hooks and eBPF, Not Either Alone
diataxis: Explanation
domain: security-privacy
topic: detection
source: 'arXiv: RECAP — Why Provenance Capture Needs Both LSM Hooks and eBPF, Not
  Either Alone (arXiv:2612.23988)'
source_url: https://arxiv.org/abs/2612.23988
date: 2026-12-16
keywords:
- knowledge-base
- detection
- security-privacy
- explanations
---
# RECAP — Why Provenance Capture Needs Both LSM Hooks and eBPF, Not Either Alone

## Overview
Provenance graphs underpin modern detection pipelines (ThreatDiag, ProvRAG, KubeRadar, PPL), and detection quality is bounded by capture completeness. The field has split into two capture camps — in-kernel Linux Security Module (LSM) hooks (CamFlow-style) and kernel-side instrumentation via eBPF (ProvBPF/saBPF-style) — each claiming superiority. RECAP is the first study to evaluate both camps *within a common framework* across five complementary dimensions, and concludes the trade-offs are orthogonal: neither camp alone suffices.

## Problem Statement
Detection systems inherit blind spots from their capture layer, but the community lacked a controlled comparison of LSM-based vs eBPF-based provenance capture: prior systems differed in what they hooked, what they recorded, and how they measured cost, making claims incomparable.

## Key Contribution
- **Unified evaluation framework** comparing both capture paradigms along five dimensions, including security-relevant properties usually ignored: file-content completeness, kernel-module-load visibility, and container-level visibility.
- **Finding: LSM misses kernel module loading events** — a gap with direct implications for rootkit and bootkit detection.
- **Finding: LSM is less sensitive to file size when recording file-content provenance**, while eBPF's content capture degrades with large files.
- **Finding: eBPF captures container provenance more effectively** than LSM-based capture — a decisive point for cloud-native detection (our KubeRadar-class systems).
- **Conclusion**: the trade-offs are orthogonal, so a hybrid capture design is necessary; RECAP offers reusable insights for provenance system developers.

## Technical Approach
Both capture stacks are reimplemented behind a common interface so identical workloads exercise identical event classes. The five dimensions test not just throughput overhead but *what is physically observable*: does the file's content make it into the graph, is a `init_module`/`finit_module` syscall visible, can events be attributed to a container/namespace? This shifts the debate from "which is faster" to "which events can each mechanism ever produce" — a capability question, not a tuning question.

## Results
No single mechanism dominates: LSM wins on content-heavy provenance stability, eBPF wins on container visibility and deployment ergonomics, and LSM's kernel-module blind spot is a structural gap no tuning fixes. The practical takeaway is hybrid capture: eBPF for container/namespace and module-load visibility, LSM for complete, stable object-content flow.

## Relevance to Our Domain
For our detection and container-security coverage, this reframes provenance from an implementation detail to a threat-model input: whatever your capture layer cannot observe, your detection graph cannot reason about. Any provenance-based IDS design note we write (CamFlow lineage, ProvBPF, KubeRadar) should now cite the LSM-vs-eBPF capability matrix — and default to hybrid instrumentation on Kubernetes hosts.

## References
- Paper: https://arxiv.org/abs/2612.23988
- Related: CamFlow https://camflow.org/ ; saBPF/ProvBPF (secure namespaced kernel audit for containers)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.23988

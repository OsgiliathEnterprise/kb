---
title: Independent Rebuilding of Rust Crates — Verifying That Published Artifacts
  Match Their Sources
diataxis: Explanation
domain: devsecops
topic: code-provenance
source: arXiv
source_url: https://arxiv.org/abs/2612.21103
date: 2026-12-15
keywords:
- knowledge-base
- code-provenance
- devsecops
- explanations
---
# Independent Rebuilding of Rust Crates — Verifying That Published Artifacts Match Their Sources

## Overview
Reproducible-build research traditionally compares two independent *rebuilds* of the same source, checking whether binaries agree. That leaves a gap: it never asks whether the published artifact actually corresponds to the published *source*. This paper closes that gap for the Rust ecosystem — rebuilding every published crate in scope from its published source archive (sources.io) and checking the result against the artifact users receive, using an automated pipeline to fix build failures along the way.

## Problem Statement
Package registries deliver compiled/prepared artifacts alongside source tarballs. If the artifact shipped to users contains anything not derivable from the published source (an extra file, a subtle tamper), classical reproducible-build comparison misses it entirely because both "independent" builds start from the same possibly-divergent inputs. Supply-chain security needs artifact-vs-source fidelity, not just build determinism.

## Key Contributions
- **Ecosystem-scale artifact-vs-source audit for Rust crates**: systematic independent rebuilds from published source archives against published artifacts.
- **Automated fix pipeline**: handles the messy reality of non-hermetic builds (toolchain pinning, environment drift) to maximize coverage rather than only succeeding on already-clean crates.
- **Headline coverage**: **65.7 %** of published crates verified as legitimate (source produces the published artifact), rising to **up to 95 %** for well-maintained crates.
- **A real finding**: **1 tampered artifact identified** — a published `.crate` containing an extra file absent from the published source.

## Technical Approach
Fetch the published source archive for each crate, rebuild independently in a controlled environment, then diff the rebuild against the distributed artifact at the file/manifest level. Build failures feed an automated remediation pipeline (dependency/version fixes) to raise verification coverage. Remaining unexplained differences are flagged for manual triage — this is where the tampered artifact surfaced.

## Results
| Metric | Value |
|--------|-------|
| Crates verified legitimate | 65.7 % overall |
| Verified for well-maintained crates | up to 95 % |
| Confirmed tampered artifacts | 1 (extra file in published `.crate` not in source) |

## Relevance to Our Domain
Concrete evidence for the artifact-provenance side of DevSecOps: reproducible builds alone are an incomplete supply-chain control — organizations consuming Rust (or any registry-based) dependencies should push toward source-to-artifact verification, SBOM attestations that bind artifact hashes to source revisions, and rebuild-on-ingest in CI. Complements the KB's existing supply-chain attestation notes.

## References
- Paper: https://arxiv.org/abs/2612.21103
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.21103

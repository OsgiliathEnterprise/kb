---
title: 'Timestamp Leakage in Flow-Based Intrusion Detection Datasets: Root Cause,
  Prevalence, and Impact'
diataxis: How-to Guide
domain: security-privacy
topic: detection
source: 'arXiv: Timestamp Leakage in Flow-Based Intrusion Detection Datasets: Root
  Cause, Prevalence, and Impact (arXiv:2612.39747)'
source_url: https://arxiv.org/abs/2612.39747
date: 2026-12-24
keywords:
- knowledge-base
- detection
- security-privacy
- how-to
---
# Detect Timestamp Leakage in Flow-Based Intrusion Detection Datasets

## Overview

This paper shows that deleting identifier and timestamp columns from flow-based intrusion detection datasets does not necessarily remove capture time. Absolute Unix time can remain inside inter-arrival-time features, and models can exploit it to distort evaluation results. The authors define five leakage channels, audit six public releases, and contribute a leak checker, a reporting checklist, and a leak-free unseen-attack baseline.

## Problem Statement

- Flow datasets are commonly cleaned by dropping obvious identifiers and the timestamp column, but time can leak indirectly into derived features.
- Leakage can make unseen-attack detection appear better or worse than it really is, depending on when held-out attacks were captured.
- Fixing one feature-level leak does not necessarily remove the broader capture schedule from the data.

## Procedure

1. **Audit the flow-extraction pipeline**, including flow-meter behavior when a flow direction contains a single packet.
2. **Re-extract flows from packets** when the original packets are available and compare the derived features with the released dataset.
3. **Patch the feature-level fault** and rerun the comparison to confirm that the leak disappears.
4. **Use identical train/test splits** for leaky and fixed features so that the effect of the leak can be measured without changing the evaluation protocol.
5. **Run the leak checker and reporting checklist** before trusting detection results.
6. **Check the remaining capture schedule separately**: benign traffic recorded during attacks can remain distinguishable even after the timestamp fault is fixed.

## Key Contribution

- Five channels through which capture time can reach flow features.
- Evidence from six public releases, including four BCCC releases affected by an NTLFlowLyzer fault.
- A leak checker, reporting checklist, and leak-free unseen-attack baseline for the main testbed.

## Results

- In the four audited BCCC releases, when a flow direction holds a single packet, its inter-arrival-time statistics contain that packet's absolute Unix time; this affects **38–75% of flows**.
- Re-extracting a day of CIC-IDS2017 from packets reproduces the leak, and patching only this fault removes it.
- At a **1% false-positive rate**, XGBoost's detection of unseen attacks is distorted in both directions across releases: reported comparisons include a rise from **13.7% to 58.6%** on one release and a fall from **93.7% to 23.6%** on another.
- On the main testbed, tree ensembles exploit the leak under every input transform tried, while neural models do so only under a quantile transform.
- The capture schedule remains after the leak is fixed: benign traffic recorded during attacks is distinguishable in **four of six releases**, and detectors exploit it in **two**.

## Relevance to Our Domain

This is a cautionary and practical result for vulnerability management and intrusion detection. Teams using public flow datasets should validate feature provenance and use time-aware splits before interpreting model performance; otherwise, leaky results cannot be corrected after the fact.

## References

- Paper: https://arxiv.org/abs/2612.39747
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.39747

---
title: 'Introducing SHARP: Autonomous, Host-Agnostic Behavioural Detection from Raw
  Endpoint Telemetry'
diataxis: Explanation
domain: security-privacy
topic: detection
source: 'arXiv: Introducing SHARP: Autonomous, Host-Agnostic Behavioural Detection
  from Raw Endpoint Telemetry (arXiv:2612.28412)'
source_url: https://arxiv.org/abs/2612.28412
date: 2026-12-18
keywords:
- knowledge-base
- detection
- security-privacy
- explanations
---
# SHARP — Autonomous Behavioural Detection Rules from Raw Endpoint Telemetry

## Overview
SHARP automates the climb up the Pyramid of Pain: instead of writing detection rules around indicators of compromise (file names, hashes, IPs — cheap for attackers to rotate), it uses a multi-agent system plus an LLM to investigate a single compromised host from **raw telemetry** and emit *behavioural* detection rules that survive artifact changes. The output is positioned as shareable threat intelligence: rules tagged with inferred intent and MITRE ATT&CK technique, validated before release.

## Problem Statement
Detection engineering leans on IoCs at the bottom of the Pyramid of Pain; renaming a binary or shifting infrastructure invalidates them. Behavioural rules are more durable but expensive to write, requiring an analyst to sift millions of raw events and abstract the attack from its incidental attributes. Prior automated approaches typically assume the attack is already known and labeled; SHARP starts from a compromised host with **no prior knowledge of the attack**.

## Architecture (Two Stages)
1. **Investigation stage** — a multi-agent system explores raw endpoint telemetry (millions of events) on the compromised host. Each finding is recorded as a *behaviour* annotated with an inferred **intent** and a corresponding **MITRE ATT&CK technique**.
2. **Rule-generation stage** — an LLM component transforms each finding into a detection rule deliberately stripped of exact-attribute dependencies (specific host names, file names, addresses).
3. **Deterministic validation gate** — only rules that (a) still detect the attack and (b) do *not* match activity on benign hosts are retained. This gate is not LLM-based, which keeps false-positive control out of the generative loop.

## Results
- Datasets: **ProvSec** (Linux exploit corpus) and **DARPA OpTC** (red-team campaign on a Windows network); rules generated from a single compromised host using five different LLMs.
- Indicator-style rules degrade when files are renamed; the generated behavioural rules stay effective across a much wider range of parameter perturbations.
- Most generated rules also identify **other victims of the same campaign** — the shareability property that makes them useful as threat intel.
- The authors flag this as preliminary work: rules are meant to support threat hunting and require further validation before fully automated deployment.

## Relevance to Our Domain
For detection-engineering and SOC automation notes, SHARP is a data point that the "LLM writes Sigma-style rules" idea now extends to *unsupervised triage from raw EDR streams*, with the crucial discipline of a deterministic validation gate — the same anti-hallucination pattern seen in [[how-to-self-evolving-static-analysis-llm-pseudo-labeling]] and [[explanation-recap-provenance-capture-lsm-ebpf]] (capture cheaply, validate deterministically). The intent + ATT&CK tagging also aligns with taxonomy-aligned pipelines ([[howto-taxonomy-aligned-llm-oss-threat-detection]]). Watch the validation-gate design if you prototype anything similar: it is what separates usable behavioural rules from plausible-sounding ones.

## References
- Paper: https://arxiv.org/abs/2612.28412
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.28412
- Pyramid of Pain (R. Hansen): https://www.riskinsight-wavestone.com/en/2017/08/soyouwant-to-defend-against-apt/

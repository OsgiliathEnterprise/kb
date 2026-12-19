---
title: 'Cyber Security in the Age of Attack Agents: A Timeline and Analysis of Agentic
  Offensive Frameworks, 2024 to 2026'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: Cyber Security in the Age of Attack Agents: A Timeline and Analysis
  of Agentic (arXiv:2612.11607)'
source_url: https://arxiv.org/abs/2612.11607
date: 2026-12-08
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Cyber Security in the Age of Attack Agents: A Timeline and Analysis of Agentic Offensive Frameworks, 2024 to 2026

## Overview
A single-author measurement/analysis paper (Bellekens, 12 pp., 5 figures, 4 tables) that assembles and categorizes the dispersed reporting on **agentic offensive frameworks** — open-source tools that hand the conduct of an intrusion to an LLM. The core artifact is an **open dataset: a timeline of 51 reported events**, from the first academic field observation of an attacking AI agent (October 2024) to agency alerts of late November 2026, each event categorized by framework and by observation type. Reporting comes from vendors, labs, agencies, and scanning projects, each with its own vocabulary, fingerprints, and counting rules — the paper normalizes this sprawl.

## Scope & Key Facts (lookup material)
- **Adoption arc**: in H2 2026 these frameworks moved from research prototypes to routine tooling of cyber-criminals *and* state-linked actors.
- **Disclosure-to-alert latency**: the gap between a framework being named publicly and appearing in governmental alerts started at **~1 year** and shrank to **~5 weeks**.
- **Counting disagreement**: published counts of exposed consoles for a *single* framework differ by a **factor of eight** across sources — disagreements over fingerprints, time windows, and whether honeypot consoles are included.
- **Machine tempo, questionable claims**: operator-infrastructure reports agree agents operate at machine tempo with little human direction; but the few reports that actually **test the results agents claim** find many of them unfounded.
- A case study traces one framework's path from first public report to agency alert; the paper closes with defender/workforce impact and a list of **measurements still lacking**.

## How to Use This Note
- Cite the 51-event open dataset (Section V) as the canonical timeline when discussing agentic attack history.
- Use the "factor of 8" console-count divergence as the standing caution for any exposed-console statistic quoted from vendor reports — always check fingerprint definitions, time windows, and honeypot inclusion.
- Treat agent-claimed attack results as unverified unless independently tested; the paper documents systematic over-claiming.

## Relevance to Our Domain
Complements the vault's `explanation-agentic-attack-framework-landscape.md` (which tracks the frameworks themselves, e.g. RTFM) with the **event/measurement layer**: who observed what, when, and how reliably. The shrinking alert-latency figure is a direct argument for automating our own threat-intel ingestion — agencies needed a year initially, five weeks by late 2026, and defenders' own pipelines must beat that.

## References
- Paper: https://arxiv.org/abs/2612.11607 (cs.CR, cs.AI)
- Open dataset: described in Section V of the paper
- Related in vault: `explanation-agentic-attack-framework-landscape.md` (2612.02502), `explanation-dayafter-long-horizon-cyber-redteaming-agents.md` (2612.11046)

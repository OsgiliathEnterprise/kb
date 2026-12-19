---
title: 'What You Scan Is Not What You Consume: Charset-Induced Smuggling in LLM Application
  Pipelines (Extended Version)'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: What You Scan Is Not What You Consume: Charset-Induced Smuggling in
  LLM Application (arXiv:2612.10582)'
source_url: https://arxiv.org/abs/2612.10582
date: 2026-12-08
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# What You Scan Is Not What You Consume: Charset-Induced Smuggling in LLM Application Pipelines (Extended Version)

## Overview

LLM applications pull in external resources — knowledge bases, agent skills — and scan them with security tooling before feeding them downstream. This measurement study shows a class of gaps that voids that protection: the scanner and the downstream consumer can *disagree about how bytes decode*. Payloads that are blocked as plain text sail through once re-encoded, because what got scanned is literally not what gets consumed. The authors audit over 20 systems and 13 charsets, build a payload-synthesis framework (PoisonedChar) exploiting the gaps, and propose countermeasures.

## Problem Statement

Input scanning assumes a shared decoders contract: the security scanner and the consuming component interpret the same bytes identically. Real pipelines involve at least three overlooked charset-processing gaps between scanner and consumer. When they diverge, the "what you scan is what you consume" principle is violated systemically, not by accident in one component.

## Key Contribution

- **Measurement study** of the charset attack surface: audit of 20+ systems (including SkillSpector and LlamaIndex) across 13 charsets (e.g., UTF-16, GBK), showing scanner/consumer charset-induced violations are widespread rather than isolated bugs.
- **PoisonedChar**: a mechanism-guided framework that systematically synthesizes charset-induced smuggling payloads via three attack vectors, grounded in an analysis of the underlying charset-transformation mechanisms.
- **Quantified bypass**: in several evaluated settings, more than 80% of inputs blocked in plain text were allowed after PoisonedChar transformation.
- **Defenses**: a lightweight mojibake detector plus general design principles for charset robustness in scanners and LLM application pipelines.

## Technical Approach

The work proceeds from mechanism to exploitation: first characterize where encoding decisions diverge along the pipeline (ingest → scan → consume), then use that mechanism model to *synthesize* payloads rather than hand-craft them — the three attack vectors correspond to distinct transformation gaps. The mojibake detector targets the observable residue of lossy/ambiguous decoding, giving a cheap runtime signal independent of any one vendor's scanner.

## Results

- Charset-induced scan/consume mismatches confirmed across the audited systems and charsets — a systemic property of current LLM app pipelines.
- >80% of plain-text-blocked malicious inputs evade scanning after charset transformation (several settings).
- Countermeasures (mojibake detection + design principles) are lightweight and apply at the pipeline level, not per-scanner.

## Relevance to Our Domain

This is the charset version of a rule our security coverage states for Web apps ("validate after decoding, in the same canonical form the consumer uses") — now shown broken across LLM RAG and agent-skill ingestion stacks. Actionable for us: any pipeline that scans skill files, documents, or knowledge-base content must pin and verify a single canonical decode (reject or normalize+rescan), scan *after* decoding with the consumer's codec, and add mojibake signals to ingestion gates. Add it to the agent-skill supply-chain checklist alongside provenance checks.

## References

- Paper: https://arxiv.org/abs/2612.10582 — Chen, Liang, Chen, Shi, Yao, Ba (arXiv, Dec 2026)
- Related: [[explanation-self-activating-llm-backdoors]] (other supply-chain vectors for agent pipelines)

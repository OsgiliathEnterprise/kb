---
title: Verifiable Software Development & Operations
diataxis: Explanation
domain: software-development
topic: ai-assisted-development
source: 'arXiv: Verifiable Software Development & Operations (arXiv:2612.02734)'
source_url: https://arxiv.org/abs/2612.02734
date: 2026-12-03
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- explanations
---
# Verifiable Software Development & Operations

## Overview

As AI becomes more involved in software development and operations, the provenance of AI-generated artifacts, the decisions made during development, and the responsibilities of the actors involved become hard to verify. **VSDO** (Verifiable Software Development & Operations) is a design framework for embedding verifiability into software development processes. It organizes evidence around three axes — **Who** (actors), **How** (processes), and **What** (artifacts) — and cryptographically links this evidence to establish a **verifiable trust chain** across the software lifecycle.

## Problem Statement

With AI increasingly participating in the SDLC, accountability erodes along three lines:

- **Provenance** — where did an AI-generated artifact come from, and what produced it?
- **Decision auditability** — which decisions were made during development, and on what basis?
- **Responsibility** — who (human or system) is accountable for a given outcome?

Without structured, verifiable evidence, organizations cannot audit AI-driven development or safely expand the scope of autonomous action.

## Key Contribution

- The **VSDO design framework** embedding verifiability across the SDLC.
- A three-axis evidence model: **Who / How / What**.
- **Cryptographic linking** of evidence into a trust chain spanning the lifecycle.
- **Programmable Verifiability**: integration of verifiable evidence with CI/CD pipelines and policy engines, so verification is automated and policy-driven rather than manual.
- Use of **verifiable credentials and presentations** for *selective disclosure* of evidence during audits and verification.

## Technical Approach

Evidence about each lifecycle event is captured along the Who (which actor/system acted), How (through which process), and What (which artifact resulted) dimensions. These evidence items are cryptographically chained so that each link can be verified against its predecessors, forming a trust chain across the whole lifecycle. "Programmable Verifiability" hooks this chain into CI/CD pipelines and policy engines: pipeline stages can assert and check verifiable claims automatically, and policies decide what must be evidenced before an action proceeds. Verifiable credentials/presentations let auditors request only the evidence they need (selective disclosure) without exposing everything.

## Results

This is a design-framework paper: it describes the VSDO architecture and workflow and argues that accumulating verifiable evidence supports **risk-based decisions**, preserves **human accountability for high-impact decisions**, and enables organizations to **gradually expand the set of tasks delegable to autonomous AI**. No quantitative benchmarks are reported; the contribution is architectural.

## Relevance to Our Domain

Relevant to secure development / DevSecOps and AI-assisted development. The Who/How/What evidence model + cryptographic trust chain + CI/CD-integrated "programmable verifiability" offers a concrete architecture for making AI-involved SDLC auditable — addressing a real gap in the KB's coverage of trustworthy AI-driven development. It pairs naturally with the information-aware/verifiable agentic SWE note (which identifies verifiability as an adoption barrier) and with supply-chain / provenance topics.

## References

- Paper: https://arxiv.org/abs/2612.02734 (cs.SE — Higashi, Otsuki)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.02734
- Related: `explanation-information-aware-verifiable-agentic-swe.md`, `reference-supply-chain-security-signing-provenance.md`

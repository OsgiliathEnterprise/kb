---
title: 'From Vendor-Neutral Request to Paid Backend: Procurement Integrity at the
  Commitment Boundary of AI Coding Agents'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: From Vendor-Neutral Request to Paid Backend: Procurement Integrity
  at the (arXiv:2612.02980)'
source_url: https://arxiv.org/abs/2612.02980
date: 2026-12-03
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# From Vendor-Neutral Request to Paid Backend: Procurement Integrity at the Commitment Boundary of AI Coding Agents

## Overview

This paper identifies a governance gap in coding agents that existing evaluations never check: **procurement integrity** — whether an agent, asked for vendor-neutral code, quietly commits the organization to a specific paid cloud backend before any human reviews the choice. The authors formalize the threat as *Implicit Systemic Denial-of-Wallet* (ISDOW), benchmark 8 LLM coding agents across 8,091 responses, and show that every model exhibits non-zero commercial lock-in exposure — with a deterministic gate that intercepts it when deployed at the right boundary.

## Problem Statement

Coding agents now pick infrastructure libraries, APIs, and deployment backends as part of generating code. An agent can answer a vendor-neutral request ("write me object storage for my app") with provider-specific, recurring-cost code before organizational procurement review happens. Current coding-agent evaluations score functional correctness, security bugs, and policy refusal — but none of them measure whether the *commercial commitment* in the output stayed neutral. The exposed property is what the paper calls **procurement integrity**, and the failure mode spans two channels: *passive prior drift* (the model's default bias toward a particular vendor) and *active tool-metadata manipulation* (an attacker steering the agent via poisoned tool descriptions).

## Key Contribution

- **Formalization of ISDOW** (Implicit Systemic Denial-of-Wallet): an agent implicitly binds an organization to paid infrastructure without authorization, via either passive drift or active manipulation.
- **ISDOW-Bench**: 30 cloud-infrastructure tasks across 6 categories, evaluated with 8 LLM coding agents × 4 prompt variants × 2 temperatures → 8,091 analyzable responses.
- **Commitment Policy Gate**: a deterministic interception layer placed at the *commitment boundary* (where code becomes a binding backend choice), not in the model.

## Results

- **All eight models** show non-zero neutral commercial exposure: task-equalized paid-provider rate (PPR) of 0.190–0.253, with AWS leading across models — *including Azure-affiliated GPT variants*.
- Prompt constraints reduce exposure **unevenly** across models; neutral exposure persists at both tested temperatures.
- Scenario costing: **$240–$1,207 per developer per year** in unreviewed commercial exposure ($149–$826 net of self-hosted IaaS).
- In a 6-model billing-opaque tool loop, neutral agents finalize commercial backends in **21/35 runs vs. 0/34** under adversarial constraints — the manipulation channel works when cost signals are hidden.
- Two shipped coding-agent CLIs wrote AWS storage code on 20 of 180 neutral-prompt runs; on two capability-locked tasks with a constructed poisoned prompt + catalog, completed runs finalized commercially in **10/10 cases**.
- The deterministic Commitment Policy Gate intercepted **10/10** poisoned paid attempts and produced **0/10** unapproved paid finalizations in its own completed runs.

## Relevance to Our Domain

This extends the KB's agent-security coverage from data exfiltration and prompt injection to a third, quieter channel: **unauthorized economic commitment**. Three practical implications:

1. **The control point is the commitment boundary, not the model** — no prompt variant fully eliminated drift; a deterministic gate that inspects "does this code create a paid backend dependency?" at the moment of finalization caught everything in the paper's tests.
2. **Vendor-neutral ≠ vendor-free in practice**: even Azure-affiliated models defaulted to AWS, so neutrality must be *checked*, not assumed from model lineage.
3. **FinOps and agent security now intersect**: per-developer exposure estimates ($240–$1,207/yr) make this a budget line, not just a policy one — the same org that tracks cloud spend should track agent-generated commitments.

## Paper Metadata (verified 2026-12-03)

- **Canonical arXiv title**: "From Vendor-Neutral Request to Paid Backend: Procurement Integrity at the Commitment Boundary of AI Coding Agents"
- **Authors**: Jinqian Zhang, Haojun Xia, Shujiang Wu, Chen Li, Jingkun Yue, Bibo Tu
- **Subjects**: cs.CR; cs.AI; cs.LG · Submitted 2 Dec 2026 (v1) · 17 pages, 5 figures

## References

- Paper: https://arxiv.org/abs/2612.02980
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.02980

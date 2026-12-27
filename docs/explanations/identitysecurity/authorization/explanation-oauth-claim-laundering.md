---
title: 'Signed but Never Verified: Securing OAuth Delegation against Prompt-Injected
  LLM Assistants'
diataxis: Explanation
domain: identity-security
topic: authorization
source: arXiv
source_url: https://arxiv.org/abs/2612.33442
date: 2026-12-20
keywords:
- knowledge-base
- authorization
- identity-security
- explanations
---
# Signed but Never Verified: Securing OAuth Delegation against Prompt-Injected LLM Assistants

## Overview
An AI assistant can act as an OAuth client while keeping its cryptographic keys intact and following the protocol exactly. The paper’s “claim laundering” attack shows that an adversary can steer request values so that a validly signed token nevertheless contains unauthorized claims. The signature establishes who signed something, not whether the claim’s origin was authoritative.

## Problem Statement
Transaction-token and token-exchange designs may allow an issuer to copy request values into signed claims without verifying their provenance. Conventional security models often assume that participants are not corrupted; that assumption misses a steerable requester who faithfully executes the protocol but supplies adversarial inputs.

## Key Contribution
- A formal steerable-agent model and the claim-laundering attack.
- Analysis of 88 Tamarin variants, including 19 independently checked with ProVerif.
- An “origin marks” repair and a Lean 4 proof of joint sufficiency under explicit assumptions.

## Technical Approach
The proposed marks distinguish issuer-verified claims from requester-asserted values. Recipients authorize only on verified values; requester assertions may narrow a decision but cannot widen it. Issuers must not elevate trust without consulting an authoritative source, and the marking signal must remain outside the requester’s ability to forge. The proof assumes that agents cannot modify the authoritative record; lateral steering within an already authorized privilege set additionally requires a task-specific user mandate.

## Results
The authors report that both examined open-source implementations sign request values without verification and that steering attacks succeed against five of seven evaluated LLMs. The repair’s guarantees are formal within the paper’s models, not a claim that every deployment is immediately safe.

## Relevance to Our Domain
This note is relevant to OAuth delegation, token exchange, and agent authorization. It cross-references the KB’s work on RFC 8693 token exchange and provides a provenance-focused checklist for signed claims.

## References
- Paper: https://arxiv.org/abs/2612.33442
- HTML: https://arxiv.org/html/2612.33442
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.33442?fields=title,citationCount,year (lookup unavailable during this run)

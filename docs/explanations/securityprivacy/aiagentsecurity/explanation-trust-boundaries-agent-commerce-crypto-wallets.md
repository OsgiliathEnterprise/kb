---
title: 'SoK: Trust Boundaries Between Agent Commerce Protocols and Crypto Wallets'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: SoK: Trust Boundaries Between Agent Commerce Protocols and Crypto
  Wallets (arXiv:2612.03456)'
source_url: https://arxiv.org/abs/2612.03456
date: 2026-12-03
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# SoK: Trust Boundaries Between Agent Commerce Protocols and Crypto Wallets

## Overview
When an AI agent pays on a person's behalf, two documents travel in parallel: the **purchase approval** carried by a commerce protocol (Google's AP2, the Agentic Commerce Protocol, Visa's TAP, Coinbase's x402) — which names a *merchant* and a *price* — and the **stablecoin transfer** signed by a crypto wallet — which names an *address* and a *token amount*. This SoK (You, Joshi, Kuehlkamp, Nabrzyski) asks the question nobody in the protocol specs appears to answer: **does any party check that those two name the same thing before money moves?** Across 6 protocol combinations audited at exact specification versions, only 4 of 29 payment-fact classifications are properly bound — and none of the four combinations that actually carry a payee address binds it.

## Problem Statement
Agent commerce stacks chain an approval (merchant + price) to a wallet signature (address + amount). The mapping between "merchant" and "address", and between "price" and "token amount", crosses a trust boundary where neither side is obligated to verify the other. A payment *fact* (payee, amount) is only safe if it is **bound**: stated by an authoritative party, preserved or checked at every hand-off, immutable before transfer, with an independently witnessed audit record. Facts that fail any leg are unbound, unobserved, stale, or unwitnessed — and the paper shows this is the norm, not the exception, in current agent-payment protocol combinations.

## Key Contribution
- A **fact-binding analysis** of 6 protocol combinations from 41 specification/code files at exact versions: only **4 of 29** fact classifications are bound; **none** of the four combinations carrying a payee address binds it.
- Concrete failure evidence: in the AP2×x402 sample, the code library **drops the merchant's payee address from the user's mandate**; in synthetic checks that stop before signing, selected provider code prepared a *configured* address and *fixed* amount instead of the approved ones.
- A pre-registered prediction (recorded before reading the files) that most x402 scheme files leave the payee to the server: **20 of 22** confirmed.
- A literature/incident cross-check: **139 of 201** entries fit one of the four failure classes — the taxonomy matches the real world, not just the specs.
- Empirical defense evaluation: with 4096 recipient-gate cases and 3456 model judgments, **deterministic comparison rejects mismatched recipients**, while LLM judges still miss some payee substitutions even when handed the approved payee.
- A candidate **conformance profile of eleven checks** that a wallet or gateway should enforce before signing.

## Technical Approach
The audit is deliberately version-exact (pinned spec and code files, not "latest") and separates four failure modes — unbound, unobserved, stale, unwitnessed — so each payment fact in each protocol combination gets an independent classification. The pre-registration of the x402 prediction before file access guards against hindsight bias in the audit. The defense experiments then test two candidate enforcers at the wallet boundary: exact deterministic comparison of approved vs signed recipient/amount, and LLM-based judgment given the approval context — measuring which substitutions each catches.

## Results
- 4/29 fact classifications bound across 6 protocol combinations; 0/4 payee-address-carrying combinations bind the address.
- AP2×x402: payee address dropped from mandate in the code library; provider sample code substituted a configured address + fixed amount pre-signing.
- 20/22 x402 scheme files leave payee determination to the server (pre-registered prediction confirmed).
- 139/201 literature/incident entries map onto the four failure classes.
- Deterministic recipient comparison rejects mismatches; model judges miss some substitutions even with the approved payee in context.

## Relevance to Our Domain
Agent payments are moving from protocol announcements (AP2, ACP, x402) to production checkouts — and this SoK is the first systematic map of where the money can actually go wrong: at the approval→signature boundary, not inside any single protocol. For anyone integrating agent-initiated payments, the eleven-check conformance profile is a ready-made audit checklist, and the core engineering lesson is that **the wallet (or gateway) must deterministically re-derive recipient and amount from the signed mandate** — never trust an LLM judge or a server-supplied address at signing time. Related: [[explanation-mcp-provider-misbinding-tool-names]] (identity misbinding in agent tooling), [[explanation-dga-jailbreak-image-tool-sets]].

## References
- Paper: https://arxiv.org/abs/2612.03456 (You, Joshi, Kuehlkamp, Nabrzyski)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.03456

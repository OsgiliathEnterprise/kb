---
title: 'GenWebSec: Adaptive Web Application Firewall Hardening with Co-Evolving LLM
  Attack and Defense Agents'
diataxis: How-to Guide
domain: security-privacy
topic: web-security
source: 'arXiv: GenWebSec: Adaptive Web Application Firewall Hardening with Co-Evolving
  LLM (arXiv:2612.04641)'
source_url: https://arxiv.org/abs/2612.04641
date: 2026-12-07
keywords:
- knowledge-base
- web-security
- security-privacy
- how-to
---
# GenWebSec: Adaptive Web Application Firewall Hardening with Co-Evolving LLM Attack and Defense Agents

## Overview
GenWebSec is an execution-grounded framework that hardens a WAF by pitting two LLM agents against each other in a closed loop: an attack agent generates and validates exploit payloads against live applications, and a defense agent synthesizes WAF rules under false-positive constraints, only to face renewed attack search. Run against ModSecurity with OWASP CRS 4.29.0, it shows that LLM-synthesized, *grouped* rules can close most bypasses with near-zero collateral damage — and that frozen rules still generalize to unseen attack models and applications.

## Problem Statement
Manual WAF rule maintenance cannot keep pace with LLM-assisted attackers who rapidly mutate payloads. Worse, defenses evaluated only against static attack corpora give no answer to the real question: do synthesized rules stay compact and effective once the attacker adapts?

## How-To: Reproduce the Co-Evolutionary Hardening Loop
1. **Stand up instrumented targets.** Host SQLi/XSS-vulnerable applications (the paper used six custom targets, plus bWAPP and OWASP Juice Shop for transfer tests) behind ModSecurity with a stock ruleset (OWASP CRS 4.29.0). Baseline first: 78.0–99.6% of application-valid payloads bypassed CRS, and every confirmed bypass also evaded Coraza and BunkerWeb under the same ruleset — stock rulesets are not a defense against adapted payloads.
2. **Run the attack agent with execution grounding.** Generate payloads with an LLM, but accept only those *validated through live application execution and WAF replay*. This filters hallucinated "attacks" that never actually work — the grounding step that makes the whole loop trustworthy.
3. **Synthesize defense rules in groups, not one-per-payload.** Have the defender emit candidate rules individually or grouped, admitted only under coverage checking and strict benign false-positive bounds. Grouped synthesis collapsed median rule counts from 93.5–297 (per-payload) to 1–3 per page while blocking 99.6–100% of confirmed bypasses on matched fixed corpora.
4. **Iterate: renew the attack search after each hardening.** Re-challenge the updated WAF with fresh attack search. Expect continued pressure — renewed search still found post-update bypasses in 19 of 60 runs — but keep hardening until convergence; grouped hardening converged to a median of one rule per run (range 1–4) and blocked 2,420 of 2,421 in-loop bypasses, with mean added false positives ≤0.28%.
5. **Freeze and validate generalization.** Lock the synthesized ruleset and test it out-of-distribution: against attacks from a *different* LLM (96.3–100% blocked) and on unseen applications (bWAPP, OWASP Juice Shop), transferred unchanged — blocking 89.4–94.9% of SQLi and 97.6–97.7% of XSS bypasses on bWAPP with zero added false positives on external benign traffic.

## Key Results
- Stock CRS bypassed by 78.0–99.6% of execution-validated payloads; bypasses portable across three WAF engines.
- Grouped rule synthesis: 1–3 rules/page vs 93.5–297 per-payload, 99.6–100% bypass blocking.
- Adaptive convergence: 2,420/2,421 in-loop bypasses blocked; added FP ≤0.28%.
- Frozen rules generalize across attack models and applications unchanged.

## Relevance to Our Domain
A concrete, reproducible recipe for teams operating WAFs (ModSecurity/CRS, Coraza, BunkerWeb): treat defense as an adversarial search problem with execution-grounded acceptance criteria and FP-bounded rule admission. The per-payload-vs-grouped rule-count collapse (≈100×) is the practical takeaway for keeping LLM-generated rule sets maintainable.

## References
- Paper: https://arxiv.org/abs/2612.04641
- Related in vault: `security-privacy/web-security/` (WAF/CRS notes), `security-privacy/ai-agent-security/`

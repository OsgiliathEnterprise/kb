---
title: Auditing Agent Recipients in Redacted Logs — When Privacy Filters Erase the Evidence
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: Did My Agent Email the Right Person? Auditing Recipients in Redacted Agent Logs (arXiv:2612.27678)'
source_url: https://arxiv.org/abs/2612.27678
arxiv_id: '2612.27678'
date: 2026-12-20
keywords:
- knowledge-base
- ai-agent-security
- audit
- privacy
- llm-agents
- security-privacy
- explanations
visibility: public
---
# Did My Agent Email the Right Person? The Auditability Cost of Redacted Agent Logs

## Overview

If your agent's logs replace email addresses with numbered aliases (a sensible privacy measure), can you still tell whether the agent contacted the *right* person? This paper shows that recipient mistakes can become **literally invisible** in privacy-filtered logs: an agent that emails the wrong Kofi produces a log identical to one that emails the right Kofi, once addresses collapse to aliases.

## Problem Statement

Agent audit trails must balance privacy (minimizing PII retention) against accountability (reconstructing what the agent actually did). The authors quantify the failure mode: redaction removes exactly the field — the resolved recipient address — needed to verify recipient-correctness mistakes.

## Key Findings

- Replaying **1,409 archived sends/forwards from WorkBench**: of 163 wrong sends, **94 produce logs identical to correct runs** after all permitted alias substitutions.
- A lookup-based checker detects only **2.5%** of these indistinguishable mistakes in the histories where they occurred. Injecting the same wrong addresses into otherwise-successful histories raises detection to **99.3%** — because successful agents typically performed directory lookups first, leaving evidence that mistaken agents never generated. The signal is not the address itself but the **provenance trail**.
- The gap persists even with *unredacted* addresses: it is the missing lookup evidence, not the redaction, that mostly does the damage.
- **Directory membership checks catch every WorkBench mistake.** In AppWorld, additionally checking that the recipient satisfies the *requested relationship* catches 23 more wrong sends to valid saved contacts that membership alone misses.
- A proposed **receipt** design compares the tool's recorded destinations against recipients resolved independently from the user's request, using aliases; local mail-server tests show the receipt must distinguish *requested* addresses from *accepted* destinations and preserve uncertainty after lost acknowledgments.

## Relevance to Our Domain

This is a concrete, quantified case for the KB's agent-observability and audit notes: **privacy filters and audit requirements interact, and naive redaction destroys detectability**. Practical guidance that falls out: (1) log the *lookup provenance*, not just the final action — that is what distinguishes mistakes from correct runs; (2) add independent resolution of the user-requested recipient and diff it against tool-recorded destinations; (3) receipts need requested-vs-accepted semantics with uncertainty on lost ACKs, mirroring mail-system failure modes.

## References

- Paper: https://arxiv.org/abs/2612.27678
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.27678?fields=title,citationCount,year
- Related: KB notes on agent trajectory audit and action logging in `explanations/securityprivacy/aiagentsecurity/`

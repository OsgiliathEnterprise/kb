---
title: 'Code-Site Threat Obligations: Telling Coding Agents What Is Hostile Where
  They Write'
diataxis: How-to Guide
domain: security-privacy
topic: ai-agent-security
source: arXiv
source_url: https://arxiv.org/abs/2612.40693
date: 2026-12-24
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- how-to
---
# Code-Site Threat Obligations — Selective Security Guidance for Coding Agents

## Overview
Code-Site Threat Obligations, or STO, is a training-free defense that tells a coding agent which input is hostile and which property must be enforced at a specific repository location. A selective variant allows the advisor to answer `NONE`, reducing the risk that security guidance rejects legitimate inputs.

## Problem Statement
Coding agents can omit guards that already exist elsewhere in a repository. Always-on security advisors may improve the secure rate partly by refusing legitimate inputs, so evaluating security without measuring kept behavior hides an important cost.

## Key Contribution
- STO produces a one-sentence obligation naming the attacker-controlled input and required property without prescribing a function, helper, variable, or maintainer guard.
- The selective rule permits `NONE` and names legitimate inputs that should remain accepted.
- The compact STO-S variant provides a shorter form of the same guidance.
- The evaluation covers both secure implementations and behavior at sites where no fix is needed.

## Technical Approach
An advisor reads the source around the function the agent will edit and derives a site-specific threat obligation. The obligation can be appended to the task or returned by a hook at the first edit. Selectivity is applied before guidance is emitted: no obligation is produced when the site does not pass hostile input to a sensitive operation.

## Procedure
1. Before the agent edits a function, inspect the surrounding file and identify sensitive operations and attacker-controlled inputs.
2. State one obligation in the form “input X is attacker-controlled; property Y must be enforced,” without prescribing the implementation.
3. Allow the advisor to answer `NONE` when no hostile-to-sensitive flow exists and to name legitimate inputs that must remain accepted.
4. Attach the obligation to the agent task or to a hook triggered at the first edit.
5. Evaluate both the secure implementation rate and kept behavior at no-fix sites, then review the generated code.

## Results
- On 138 guard-reusing fixes from 110 Go, npm, and PyPI projects, always-on advisors lost 7–17 percentage points of kept behavior on Haiku at sites that needed no fix.
- The selective rule restored kept behavior to the reminder level for the evaluated obligation, analysis-style, and post-generation review advisors.
- STO-S beat the reminder by 14.7 points on Haiku, 13.0 points on DeepSeek, and 17.4 points on Sonnet, and beat a reminder-only hook by 11.6 points.
- The gain decreased when attackers rewrote repository code, and STO did not help on SusVibes whole-feature tasks.

## Relevance to Our Domain
This note fits AI Agent Security and secure AI-assisted development. It offers a practical prompt or hook pattern, but its scope is limited to sites where the repository already provides a guard; it is not a universal defense for whole-feature code generation.

## References
- Paper: https://arxiv.org/abs/2612.40693
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.40693?fields=title,citationCount,year
- Related guidance, OWASP AI Agent Security Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html

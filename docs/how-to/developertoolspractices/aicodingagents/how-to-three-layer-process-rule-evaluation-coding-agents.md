---
title: Evaluating Process Rules for AI Coding Agents — Compliance, Transfer, and Judge Reliability
diataxis: How-to
domain: developer-tools-practices
topic: ai-coding-agents
source: 'arXiv: Evaluating Process Rules for AI Coding Agents: A Three-Layer Framework for Compliance, Transfer, and Judge Reliability (arXiv:2612.27948)'
source_url: https://arxiv.org/abs/2612.27948
arxiv_id: '2612.27948'
date: 2026-12-20
keywords:
- knowledge-base
- ai-coding-agents
- evaluation
- developer-tools-practices
- how-to
visibility: public
---
# How to Evaluate Post-Incident Process Rules for Coding Agents (Three-Layer Framework)

## Goal

Determine whether a "never do X again" rule you added to a coding agent's instructions after an incident actually works — beyond the incident that inspired it — without fooling yourself with an unreliable LLM judge.

## Context

Teams respond to agent mistakes by writing process rules ("always run tests before committing", "never edit config outside the allowlist"). The intuitive check — rerun the incident task and see if the violation disappears — is the *weakest possible* test. This paper, synthesizing two preregistered studies (OSF 5grnt, bc5fd), operationalizes a stronger evaluation across three layers.

## Procedure

1. **Derive rules from logged incidents.** Each rule must trace to a concrete, recorded agent mistake. (The study used 4 rules → 12 tasks: per rule, the incident task plus two *held-out incidents sealed before the rule was written*.)
2. **Layer 1 — Compliance:** does the agent follow the rule at all? Screen first: if an agent never violates the rule even without it, it cannot enter the primary comparison and tells you nothing.
3. **Layer 2 — Transfer:** evaluate violations on **held-out incidents sealed before rule-writing**, not just the incident task. In the registered study, the OpenAI agent's violations on the incident task fell 6/6 → 0/6 with the rule, **but stayed 6/6 on the held-out task** — rule compliance was incident-local. Checking only the incident task overstates rule effectiveness (observed twice, same rule/task pair, one vendor).
4. **Layer 3 — Judge reliability:** audit the automated judge against a human reviewer. The study's judge matched the human on audited OpenAI runs (**kappa = 1.0**, 12–13 runs); for the Claude agent kappa was not estimable (no violations to score), and a kernel-trace audit surfaced **6 unresolved judge-kernel discrepancies among 89 runs the judge rated compliant**.
5. **Guard against solvability confounds.** The registered hypothesis on "correct runs" failed both studies: no compared run was both test-passing and violation-free — so compliance must be measured separately from task success, or rules look effective only on tasks the agent can solve anyway.

## Interpreting Results

- Rules that fix the incident task but not held-out incidents are **memorized patches, not behavioral constraints**.
- A judge agreeing with humans on *detected* violations is not proven reliable on *compliant* runs — the 89-compliant/6-discrepancy audit shows false negatives hide where agreement statistics are silent.
- Preregister the comparison; the second study reran the sealed design on a new machine with the first study's results known, strengthening the transfer-null finding.

## Relevance to Our Domain

Directly applicable to anyone curating AGENTS.md-style rule files or agent skills: the paper supplies the **evaluation protocol** (sealed held-out incidents, compliance/transfer/judge layers) that most team "we added a rule and it works" workflows lack, and two sobering base rates: incident-only validation overstates effect, and LLM judges under-detect violations.

## References

- Paper: https://arxiv.org/abs/2612.27948
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.27948?fields=title,citationCount,year
- Related: KB notes in `how-to/developertoolspractices/aicodingagents/` and `explanations/developertoolspractices/verificationevaluation/`

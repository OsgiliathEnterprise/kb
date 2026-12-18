---
title: Nobody Reads the Code Anymore — Price the Risk Instead of Guarding the Code
diataxis: Explanation
domain: software-development
topic: ai-assisted-development
source: 'arXiv: Nobody Reads the Code Anymore. Time for Software Engineering! (arXiv:2612.26924)'
source_url: https://arxiv.org/abs/2612.26924
date: 2026-12-18
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- explanations
---
# Nobody Reads the Code Anymore — The "Let Go and Price the Risk" Position

*Editorial note (2026-12-18): re-grounded against the arXiv v1 abstract after an audit; an earlier version inverted the paper's thesis (it does NOT call for stronger review gates — it argues for abandoning universal code-guarding) and misattributed its authorship.*

## Overview
Destefanis and Graziotin open with the observation that AI agents write the code, other agents review it, and in a growing number of teams it **ships without a person reading the diff**. Against the mainstream reflex — adapt code review, governance and quality control so a person stays in control of every change — they take the contrarian position that for **business and consumer software, it is time to let go: stop guarding the code and price the remaining risk**, the way businesses price most other risks.

## Key Arguments
- **Risk-priced checking**: how much checking a change needs should depend on **what its failure would cost**, not on a blanket "human reads every diff" rule. A pricing/expected-loss framing replaces uniform review.
- **Review loses its point**: if nobody reads the code, human code review as a universal gate no longer does the job it was designed for.
- **Technical debt needs a second look**: with agents doing the reading, the classic "we read it later" justification for debt changes character.
- **Requirements come back into focus**: when implementation is cheap and unread, the specification/requirement layer is where human attention should shift (the paper's "Time for Software Engineering!" reframing).

## Position in the Field
This is a **polemic position paper**, deliberately opposing the verification-gate mainstream (independent verification, formal gates, review-as-correctness-check). Both camps start from the same observation — code production has become near-free and unread — but draw opposite prescriptions: build stronger verification infrastructure (see [[how-to-writer-reviewer-agents-tapeless-adjoints]]) vs. triage guarding effort by failure cost. The split is worth holding explicitly when designing AI-first engineering workflows.

## Relevance to Our Domain
The cost-tiered checking idea maps cleanly onto our own KB/agent pipelines: gate hard where failure is expensive (security-sensitive code, published notes), gate lightly where it is cheap to roll back (drafts, internal tooling). Pairs as thesis/antithesis with our independent-verification work ([[reference-ccfbench-llm-code-review-reliability]], [[how-to-writer-reviewer-agents-tapeless-adjoints]]).

## References
- Paper: https://arxiv.org/abs/2612.26924
- Related: reference-ccfbench-llm-code-review-reliability, how-to-writer-reviewer-agents-tapeless-adjoints

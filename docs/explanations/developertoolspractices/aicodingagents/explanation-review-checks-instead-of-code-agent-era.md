---
title: Software Engineering After Human Comprehension? Review the Checks Instead of
  Code
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: 'arXiv: Software Engineering After Human Comprehension? Review the Checks
  Instead of (arXiv:2612.01434)'
source_url: https://arxiv.org/abs/2612.01434
date: 2026-12-03
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# Software Engineering After Human Comprehension? Review the Checks Instead of Code

## Overview
A position paper by Christoph Treude arguing that human code review as currently practiced cannot keep up with AI coding agents — and that the fix is not to review faster, but to **review something else**: independently established verification criteria instead of every line of agent-generated code. The proposed practice is called **review-by-exception**.

## The Review Bottleneck
Coding agents now produce code faster than developers can read it. Treude's argument rests on two problems that Bainbridge identified more than 40 years ago in the study of human–automation interaction:

1. **Rare-failure detection.** Human operators are poor at spotting infrequent failures in a high-volume stream — exactly the situation when an agent emits thousands of lines per day.
2. **Skill decay (the automation paradox).** The more work is delegated to automation, the faster humans lose the skills needed to step in and intervene when the automation fails.

Simply speeding up code review addresses neither problem: it still requires human comprehension of each change, and it accelerates exactly the skill-decay dynamic Bainbridge warned about.

## Review by Exception
The paper's proposal: shift acceptance from "a human read this diff" to "this change satisfies independently established verification criteria." Concretely, human review becomes *required* only for:
- **Changes to specifications and verification mechanisms** — the checks themselves must stay under human authority, since they are now the gate.
- **Changes outside pre-defined authorized classes** — routine changes within a class the team has pre-approved (with its associated checks) pass without line-by-line review.

Everything else is accepted on the strength of the checks: tests, static analysis, formal or property-based verification, contract conformance — whatever criteria were established *before* the change was made.

## Limits and Implications
The paper discusses where review-by-exception breaks down (criteria that are themselves incomplete, classes that drift out of scope, verification mechanisms that agents can game) and draws implications for:
- **SE practice:** what teams should invest in (verification infrastructure) versus retire (universal line-by-line diff review).
- **AI safety:** automation paradox dynamics apply to AI systems whose outputs humans supervise at scale.
- **AI governance:** accountability shifts toward whoever authorizes the verification criteria and the exception classes.

## Relevance to Our Domain
This is a conceptual companion to the KB's practical notes on agent code quality (e.g., code-slop in long-horizon agents): it reframes the problem from "how do we review agent output faster" to "which checks can we trust as substitutes for comprehension, and who owns them." The Bainbridge framing gives teams a principled reason to budget engineering time into verification tooling rather than review throughput.

## References
- Paper: https://arxiv.org/abs/2612.01434
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.01434

---
title: 'Claude Opus 5.6 vs 5.5: Task-Based Benchmark Results and Evaluation Gaps'
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: TheNewStack
source_url: https://thenewstack.io/claude-opus-5-6-tested/
date: '2026-12-25'
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# Claude Opus 5.6 vs 5.5: Task-Based Benchmark Results and Evaluation Gaps

The New Stack compared Claude Opus 5.6 and Opus 5.5 through Anthropic's API using three custom tasks. Each model was run once per test at default settings; Claude Haiku 4.5 was run first as a baseline. These are task-specific results, not a standardized public benchmark or a statistical model ranking.

## Test design

| Test | Concrete task | Scoring approach |
| --- | --- | --- |
| Fix real bugs v2 | Restore 21 real bug fixes in NetworkX, with one example per bug | 71 points; the article distinguishes reported fixes from fixes that actually work |
| Code review | Review 25 recreated problems in Rich without fixing them | 37.5 points; real findings earn points and fabricated findings lose points |
| Design match | Write CSS from an unstyled page and six screenshots without opening the page | 200 points; the finished page is compared with the design |

## Reported results

| Measure | Opus 5.6 | Opus 5.5 |
| --- | ---: | ---: |
| Fix real bugs score | 54 / 71 | 49 / 71 |
| Bugs fully fixed | 13 / 21 | 11 / 21 |
| Code review score | 19.5 / 37.5 | 9 / 37.5 |
| Planted problems found | 13 / 25 | 6 / 25 |
| Design match score | 198.2 / 200 | 187.2 / 200 |
| Total score | 271.7 / 308.5 | 245.2 / 308.5 |
| Turns | 60 | 350 |
| Input tokens | 5,627,455 | 30,261,944 |
| Output tokens | 195,318 | 195,074 |

The article also reports that Opus 5.6 made 35 measured design mismatches versus 252 for Opus 5.5 across 3,942 checked locations. In the code-review test, Opus 5.6 produced 42 reports; 26 of the 27 reports that did not match a planted change were also present in the original Rich code. That detail matters: extra findings should not automatically be classified as false positives.

## What the evaluation does and does not establish

- **Verification is separate from self-report.** Opus 5.6 said it fixed all 21 bugs, but only 13 were fully fixed. A model's completion claim is not an acceptance test.
- **The harness changes the result.** Opus 5.5 reran existing tests 27 times and created new examples once; Opus 5.6 reran existing tests 17 times and created new examples. The article associates the three bugs where 5.6 outscored 5.5 with its new examples, but this is one observed run.
- **Cost and token claims are workload-specific.** The article describes lower cost for 5.6, but the exact price depends on model pricing, task mix, and whether turns or tokens dominate the bill.
- **Small custom suites have limited generalization.** One run per test, default settings, and manually inspected findings do not provide confidence intervals or coverage of other domains.

![Diagram 1 — explanation-claude-opus-5-6-vs-5-5-task-benchmark](explanation-claude-opus-5-6-vs-5-5-task-benchmark-excalidraw-1.svg)

## Follow-up comparison with Fable 5.2 (2026-12-29)

A later New Stack article reran Fable 5.2 on the same three custom tasks. It also changed the code-review scoring so that each extra confirmed problem earns points. Reported results were:

| Measure | Opus 5.6 | Fable 5.2 |
| --- | ---: | ---: |
| Fix real bugs score | 54 / 71 | 56 / 71 |
| Code review score | 45.5 | 36.5 |
| Design match score | 198.2 / 200 | 190.1 / 200 |
| Total score | 297.7 | 282.6 |
| Turns | 60 | 492 |
| Input tokens | 5,627,455 | 48,564,205 |
| Output tokens | 195,318 | 787,350 |
| Reported cost | $11.77 | $61.31 |
| Reported wall time | 2,168 s | 10,605 s |

Fable fully fixed 14 of 21 bugs and found 23 of 25 planted review problems, compared with 13 for Opus. Opus nevertheless produced 26 extra confirmed review problems versus two for Fable, explaining the higher Opus review score under the revised rubric. The 45.5 Opus code-review score is therefore not directly comparable with the 19.5 score in the earlier table.

These remain single-run, custom-harness results. They support task-specific conclusions, not a general model ranking, and the benchmark metrics were not independently reproduced in this run.

## Related notes

- [Devin Neon vs Opus 5.5: session-level evaluation](explanation-devin-neon-vs-opus-session-evaluation.md) — a different evaluation that emphasizes working style rather than task scores.
- [Reasoning Effort Dominates Cost: GPT-6.2 Astra vs Claude Fable 5.2](explanation-gpt62-astra-vs-fable52-token-economics.md) — separate production-billing cost analysis involving Fable 5.2.

## References

- [The New Stack: Claude Opus 5.6 vs. Opus 5.5 — Anthropic said it's substantially better, so we tested it](https://thenewstack.io/claude-opus-5-6-tested/)
- [The New Stack: Anthropic's new Claude Opus 5.6 beats Fable 5.2](https://thenewstack.io/anthropic-opus-sonnet-5-6/)
- [The New Stack: Claude Opus 5.6 vs. Fable 5.2 — three custom coding tests](https://thenewstack.io/claude-opus-vs-fable/)

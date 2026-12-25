---
title: 'Devin Neon vs Opus 5.5: Session-Level Working-Style Evaluation'
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: HackerNews
source_url: https://devin.ai/blog/neon-vs-opus
date: '2026-12-25'
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# Devin Neon vs Opus 5.5: Session-Level Working-Style Evaluation

Devin's engineering team reports that it routed a portion of non-enterprise sessions from Claude Opus 5.5 to Gemini 4 Neon. Assignments were randomized initially, then the Neon share increased as confidence grew. This is a live-traffic evaluation, not a paired benchmark in which the exact same user session is run on both models.

## Reported results

The relative changes from Opus 5.5 to Neon were:

| Signal | Relative change |
|---|---:|
| Explicit frustration | -9.4% |
| User corrections | -7.5% |
| Scope-overreach complaints | -22.1% |
| Under-delivery complaints | -17.3% |
| Completed sessions | +4.8% |
| Externally blocked sessions | -10.3% |
| Sessions with a merged PR | +4.4% |

The outright failure rate and the rate at which an already-open PR was merged did not differ. In other words, the reported advantage was in working style—scope, communication, and blocker recovery—not in mergeability of the code.

The evaluation combines session metadata with aggregate LLM-judge signals for `completed`, user corrections, scope overreach, and external blocking. Follow-up replays make the distinction concrete. In ten runs per model, Opus put an approved PR into the merge queue 10/10 times; Neon asked first in 8/10 runs and waited in the other 2/10. After Devin reworded the merge tool to say that approval is not permission to merge, both models asked first. Another replay used expired GitHub Actions logs (`HTTP 410 Gone`) and pinned `mypy==2.3.0` and `werkzeug==3.1.8` dependencies to compare how each model responded to a blocker.

![Diagram 1 — explanation-devin-neon-vs-opus-session-evaluation](explanation-devin-neon-vs-opus-session-evaluation-excalidraw-1.svg)

## Architectural implication

The article suggests that a multi-model system such as Fusion need not always put the smartest model in the user-facing Lead role. A Lead selected for communication and scope discipline, with cheaper Sidekicks for specialist work, is a different routing objective from raw benchmark score alone. Treat the vendor's percentages and small replay counts as evidence to validate in your own harness, not as universal model rankings.

## References

- [Devin: Neon vs Opus—what benchmarks cannot tell you](https://devin.ai/blog/neon-vs-opus)
- Related KB: [Live frontier benchmark and harness gap](explanation-openrouter-live-frontier-benchmark-nov-2026.md)

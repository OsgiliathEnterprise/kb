---
title: Perplexity's React rendering fix and reproducible agent performance loop
diataxis: Explanation
domain: programming
topic: frontend-javascript
source: TheNewStack
source_url: https://thenewstack.io/perplexity-agents-faster-sessions/
date: '2026-12-26'
keywords:
- knowledge-base
- frontend-javascript
- programming
- explanations
---
# Perplexity's React rendering fix and reproducible agent performance loop

The New Stack reports that a Perplexity scrolling component passed a new JavaScript object to React's `dangerouslySetInnerHTML` on every render. React therefore rewrote an inline stylesheet even when the underlying CSS had not changed, causing style recalculation across the page during streamed answers. Reusing the same object removed that invalidation trigger.

The reported result was a median WebKit frame interval reduction from 119 ms to 13 ms, an 89% improvement in a 30-turn conversation test. Perplexity also reports session-switch time falling from 860 ms to 545 ms (37%) and signed-in median load time from 1.34 s to 1.14 s (15%). These figures are vendor-reported and depend on the test workload.

## The reusable performance loop

Perplexity's engineering post describes a more general pattern for coding agents:

1. Choose a user-facing metric such as `thread-loaded` or `thread-blocking`.
2. Give the agent a persistent workspace with a replay harness, fixtures, baseline measurements, and run-to-run variance.
3. Test one change at a time under the same workload and require identical output.
4. Roll out through a feature flag and a held-out experiment; an engineer reviews and ships.
5. Monitor production metrics daily and turn regressions into new harness cases.

The architectural lesson is to separate **measurement**, **reproduction**, and **authority**: agents can generate and test candidate fixes, while deterministic baselines and human review decide what ships. Avoid treating a single benchmark or a model's claim of improvement as proof of a production regression fix.

## References

- [The New Stack: Perplexity agents, session switching, and the React fix](https://thenewstack.io/perplexity-agents-faster-sessions/)
- [Perplexity: How Perplexity made sessions faster](https://www.perplexity.ai/hub/blog/how-perplexity-made-sessions-faster)

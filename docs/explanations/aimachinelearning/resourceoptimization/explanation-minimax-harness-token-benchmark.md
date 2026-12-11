---
title: 'Harness, Not Model: The MiniMax 8-Harness Token Benchmark (Same Checkpoint,
  ~3x Cost Spread)'
diataxis: Explanation
domain: ai-machine-learning
topic: resource-optimization
source: TheNewStack
source_url: https://thenewstack.io/minimax-harness-token-benchmark/
date: '2026-12-10'
keywords:
- knowledge-base
- resource-optimization
- ai-machine-learning
- explanations
---
# Harness, Not Model: The MiniMax 8-Harness Token Benchmark

## Overview

MiniMax published a technical report (Dec 9, 2026) evaluating **eight agent harnesses with the *same* M4 model checkpoint across 230 tasks** (software engineering to deep retrieval). Headline: the same model consumed **nearly 3x more raw tokens depending on the harness**, while aggregate benchmark scores barely moved. The bill is a harness property, not a model property — the same conclusion Philipp Schmid's bash-only harness experiment reached from the other direction (see `../agent-architecture/explanation-bash-only-harness-token-economics.md`), but this time with a controlled, fixed-checkpoint, multi-harness comparison.

![Tokens per task by harness](diagram-minimax-harness-token-benchmark.svg)

## The headline numbers (default configurations)

| Harness | Aggregate score | Raw tokens / task |
|---|---|---|
| Claude Code | **58.18%** (best) | **48.23M** (highest) |
| MiniMax Code | 57.59% | 20.68M (**-57.1%** vs Claude Code) |
| OpenAI Codex | 56.90% | 21.31M |
| pi (open source) | 54.19% | **17.35M** (lowest) |

- Score spread across the field: ~4 percentage points. Token spread: ~2.8x. "No statistically significant difference" between Claude Code and MiniMax Code scores.
- **Caching narrows cost gaps**: MiniMax Code consumes ~3% fewer tokens than Codex, but after prompt caching the estimated *cost* advantage shrinks to **0.4%** — versus a 55.1% cost advantage over Claude Code. Raw-token deltas are not cost deltas once cache pricing is applied (see `explanation-claude-prompt-cache-ttl-economics.md`).

## Where MiniMax says the savings come from

1. **On-demand tool search**: when an MCP catalog exceeds **64 tools**, BM25 retrieves relevant tools and their schemas are loaded only as needed — which also **preserves the cached prompt prefix** (schema churn would invalidate it).
2. **Programmatic tool calling (default in MiniMax Code)**: the agent writes a JavaScript program executed in a **QuickJS WebAssembly sandbox** — e.g. several file searches in one program, results filtered *locally* before anything returns to the model.
3. **Browser-action batching + condensed snapshots**: one browser-automation task went from **15.9M → 1.43M tokens** and **132 → 26 model requests** by batching actions and reducing page snapshots to **one line per actionable element**.
4. Measured effects: **WebArena Verified** (210 tasks): -40% tokens, score *rose* 81.0 → 82.9. **OSWorld 2.1**: -51% tokens, score 62.8 → 69.2. Cutting context noise did not hurt quality here — it helped.

## Independent replication says: measure carefully

JP Caparas (Sulat) ran M4 through MiniMax Code, Claude Code, and opencode on three tasks; **each harness won the token count on one task** — no harness was uniformly cheapest:

- Fix five seeded bugs (median tokens): Claude Code 111K, MiniMax Code 159K, opencode 260K.
- Repository investigation: opencode 38K, Claude Code 120K, MiniMax Code 160K.
- Build a browser focus timer: MiniMax Code cheapest.

Methodology lessons (worth adopting for any harness eval):
- **One run proves little**: same harness, same bug fix ranged **93K–173K tokens** across runs. Run each task several times.
- **Defaults can decide a run**: opencode's 32K token output limit was exhausted by M4's *thinking* before it wrote a file.
- Caparas' tasks were too small to exercise Tool Search / programmatic tool calls / the coordinator — "my results neither confirm nor contradict" MiniMax's numbers. Verify completion with **tests**, and compute inference cost **per token type** (input/output/cache), not raw totals.
- Disclosure note: Caparas is an ambassador for OpenAI, Firecrawl and Devin.

## Practical takeaways

- When choosing or tuning a coding-agent harness, treat **tokens/task as a first-class metric alongside score**, measured over repeated runs with a fixed checkpoint.
- High-yield harness levers, in rough order of evidence here: tool-schema diet (BM25/on-demand loading), local filtering of tool output (sandboxed programmatic calls), snapshot condensation, action batching.
- Always translate token deltas into **cache-aware cost** before believing a vendor's percentage.

## References

- **The New Stack — The same AI model used nearly 3x more tokens, and the model wasn't the reason**: [https://thenewstack.io/minimax-harness-token-benchmark/](https://thenewstack.io/minimax-harness-token-benchmark/)
- **MiniMax harness report announcement (X)**: [https://x.com/MiniMax_AI/status/2130562277208420363](https://x.com/MiniMax_AI/status/2130562277208420363)
- **MiniMax Code (open source)**: [https://github.com/MiniMax-AI/minimax-code](https://github.com/MiniMax-AI/minimax-code)
- **Caparas independent replication (Sulat)**: [https://news.sulat.com/2026/12/09/minimax-code](https://news.sulat.com/2026/12/09/minimax-code)
- Related in KB: bash-only harness token economics (`../agent-architecture/explanation-bash-only-harness-token-economics.md`), prompt-cache TTL economics (`explanation-claude-prompt-cache-ttl-economics.md`)

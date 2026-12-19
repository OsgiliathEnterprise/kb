---
title: Principles of Loop Engineering for Autonomous AI Agent Loops
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: HackerNews
source_url: https://jonathannen.com/principles-of-loop-engineering/
date: 2026-12-15
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# Principles of Loop Engineering for Autonomous AI Agent Loops

**Loop engineering** is the design of loops that let AI work autonomously: produce output, evaluate results, and apply corrections — repeatedly. The article distils nine principles from running production agent loops (bugfixes, patching, monitoring, docs, code review) at a startup.

## The two preconditions

1. **A strong understanding of what you are iterating towards.** The goal should be directly or indirectly measurable or observable. The aim is not a march to perfection but **meta-stability**: adaptability matters more than strict correctness at a moment in time, and you must avoid sitting in a local maximum.
2. **Tolerance for a level of regression.** You understand the consequence, you can measure it, and you can test, control, and revert changes (forward-only correction or literal reverts).

![Loop engineering control system](diagram-loop-engineering.svg)

## The nine principles

### 1. Backpressure
Stop producing PRs when the review queue is full. Pause a loop when its open PRs reach a per-loop limit `L` (bugfix, patching, monitoring and FIXME loops would each fill the queue by lunchtime otherwise). Throughput follows from review capacity `C` and the automerge ratio `A`:

```
T (throughput) = C / (1 − A)
```

Example: 100 merged PRs in a day with 23 automerged means `77 / (1 − 0.23) = 100`. Doubling to 200 came from improving the automerge process, not reviewing more. As `A → 100%`, review capacity stops being the bottleneck and CI/CD speed and user absorption dominate.

### 2. Avoid cycles
One owner per output. If two agents own the same asset you get oscillation (A changes X, B reverts it) — instability plus burned tokens. Model loops as a **DAG**: outputs flow to downstream agents, never backwards. Where ownership is hard to guarantee (coding agents), track merge conflicts as a proxy and pause the loop at a threshold.

### 3. Close the loop
A feature that ships and never gets feedback is an open loop; systems carry more than you think, and they collapse at a cliff, not a slope. Tie loops to trustworthy measures first (usage, bugs) before attempting revenue. Concrete pattern: an agent with access to PostHog session recordings finds problems in recordings and fixes them (stale data after back-navigation, invisible login error messages).

### 4. Give loops a purpose
One **single, measurable purpose** per loop. Resist "mega loops" (find + build + document + measure). Agents have tunnel vision: an agent building a feature *and* its docs will over-weight that feature (verbose comments for minor changes). Make docs a separate scheduled loop that reviews whole features with no stake in any task; keep intermittent concerns (e.g. performance) as their own loops.

### 5. The codebase is the harness
Keep the agent harness (bots' markdown files, databases, MCPs, code-review tooling, instructions) **in the repo** with the product — then improvements compound. A bug fix fixes one bug; a change to the instructions applies to every change after it. Author's split: roughly half of each day goes to the harness ("Axe Branch"). Automerge detail: an evaluator sorts each PR by how many eyes it needs; a separate agent grades how far the PR description can be trusted.

### 6. A loop has to be able to subtract
If no loop can remove code, the loop is incomplete.

### 7. Slow feedback makes a loop unstable
The later the measure, the more there is to revert. Cheap builds and easy rollback give you confidence to push harder. (Reported win: git-trailer check-listing cut duplicate CI work; a third of CI time was agents re-listing `tsc`/lint/unit tests that the PR build re-ran.)

### 8. The loop cannot rewrite its own instructions
… but a **supervisor loop** can rewrite subordinate instructions. Keep the separations: reviewers didn't write the PR and run on a different model; the "cold read" works from the diff and codebase alone; docs loops never see the originating tasks.

### 9. Stop triggers and a kill switch
Numeric stop triggers (open-PR limit, merge-conflict threshold, automerge grading — PRs graded below A cannot automerge; architecture/security/interface changes always wait for a human) plus a manual kill switch — the Toyota **andon cord** analogue: stop the line, fix the tool before continuing.

## When to use these patterns

- You run scheduled coding-agent automations (fix-agents, dependency patching, docs bots).
- You are designing multi-agent systems where write ownership or feedback timing is unclear.
- Your PR queue is the bottleneck for agent-generated changes.

## Related notes

- `../../developer-tools-practices/ai-coding-agents/` — coding-agent behaviour and evaluation notes
- `../multi-agent-systems/` — ownership and coordination between agents

## References

- [Principles of Loop Engineering — jonathannen.com](https://jonathannen.com/principles-of-loop-engineering/) (original article)
- [The Importance of Backpressure](https://jonathannen.com/the-importance-of-backpressure/)
- [The Codebase Is the Harness](https://jonathannen.com/codebase-is-the-harness/)
- [Missing Parts of the Loop](https://jonathannen.com/missing-parts-of-the-loop/)

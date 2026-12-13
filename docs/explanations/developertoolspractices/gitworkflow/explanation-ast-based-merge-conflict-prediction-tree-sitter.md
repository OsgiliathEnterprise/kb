---
title: AST-Based Merge Conflict Prediction — Symbols Are the Right Unit, Not Lines
diataxis: Explanation
domain: developer-tools-practices
topic: git-workflow
source: DEV.to Tech News
source_url: https://dev.to/muhammad_abdullahshah_96/i-built-a-merge-conflict-predictor-that-ignores-lines-and-reads-the-ast-instead-38fh
date: 2026-12-05
keywords:
- knowledge-base
- git-workflow
- developer-tools-practices
- explanations
---
# AST-Based Merge Conflict Prediction — Symbols Are the Right Unit, Not Lines

Git's definition of a merge conflict is narrower than it should be. Two branches change the same *lines* → conflict. Two branches touch the same *function* from different files and never collide on lines → git merges cleanly and congratulates you. Then production breaks. That "clean" merge is the dangerous one: one person refactors a function while another adds a call to it, the merge goes through without a peep, and the bug report arrives a week later.

The fix in the PRISM project (an AI-powered git time machine) is a conflict predictor built on one idea: **lines are the wrong unit; symbols are better.**

## The approach

1. Parse the merge-base and both branch heads into ASTs with **tree-sitter**.
2. Extract the symbols — functions, classes, methods.
3. Flag overlap between the two sides: both branches touching the same symbol is risk, *even across different files*.
4. Saturate the score so one hot file cannot dominate the whole prediction.

It's exposed as `POST /repos/{id}/predict-conflict`, with a branch-compare UI showing a risk bar and the overlapping symbols listed — so the number is inspectable instead of magic. The predictor answers exactly one narrow question: *did these two branches step on the same symbols?* That is cheap to answer, and it catches precisely the class of breakage git itself cannot see. It does not replace tests or review; a planned next step is semantic code ownership with embeddings, which should catch cases where even symbol names diverge.

![Diagram 1 — explanation-ast-based-merge-conflict-prediction-tree-sitter](explanation-ast-based-merge-conflict-prediction-tree-sitter-excalidraw-1.svg)

## The unglamorous parts took most of the time

Two engineering details are what separate a demo from a tool:

- **Missing grammar packages.** Tree-sitter grammar packages aren't always installed on the machine. The first version crashed when one was missing — which made it a demo, not a tool. Now the service degrades to line-level scoring when a grammar is absent.
- **Method detection inside class bodies** broke twice before the tree-sitter queries finally caught it. Queries for methods are fiddlier than function queries (methods live nested in class scopes).

Test state at shipping: 9 new tests, 39 passing overall.

## Why this matters for review workflows

Line-based conflict detection answers "did we touch the same text?" — a question that is easy to satisfy and easy to pass while still breaking behavior. Symbol-level overlap answers "did we change the same *thing*?", which is what actually predicts breakage from refactors, call-site additions, and cross-file edits. The cost of the check (parse + set intersection) is trivial compared to a week-later bug report, so it fits naturally into pre-merge CI or branch-compare UIs as an advisory signal — cheap enough to run on every merge request, specific enough that a reviewer can act on the listed symbols instead of trusting a score.

## Current state (December 2026)

- **tree-sitter is at v0.27.2** (released November 2026). The incremental-parsing + query architecture this predictor leans on has been stable for years; recent releases are mostly correctness fixes (e.g., terminal `ERROR` node handling in `ts_node_has_error`, WASM supertype-map copy, a Zig backport). The "missing grammar package" pitfall still stands — the practical mitigation is unchanged: pin a language pack per supported language and degrade to line-level scoring when one is absent.
- **The formal case for symbol/AST-level merging is now in the literature.** Mori & Hashimoto, *On the Correctness of Software Merge* (arXiv:2607.07987, ASE 2026) give a categorical treatment of merge correctness and survey fine-grained, AST-level tools that handle version pairs line-oriented mergers cannot — independent academic backing for the "lines are the wrong unit" premise.
- **The planned embeddings step is an active research area.** Symbolic-execution approaches to *semantic* merge conflicts and LLM-based AST-diff conflict resolution both exist as of 2026, so "semantic code ownership with embeddings" is a live direction rather than a speculative one — expect published baselines to compare against.

## References

- [I built a merge-conflict predictor that ignores lines and reads the AST instead (DEV.to)](https://dev.to/muhammad_abdullahshah_96/i-built-a-merge-conflict-predictor-that-ignores-lines-and-reads-the-ast-instead-38fh)
- [tree-sitter — incremental parsing for programming tools](https://tree-sitter.github.io/tree-sitter/)
- [tree-sitter releases (v0.27.2, Nov 2026)](https://github.com/tree-sitter/tree-sitter/releases)
- [Mori & Hashimoto, On the Correctness of Software Merge (arXiv:2607.07987, ASE 2026)](https://arxiv.org/abs/2607.07987)

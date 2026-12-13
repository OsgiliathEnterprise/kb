---
title: 'SWE-Fuzz: Coding Agents Are Autonomous Software Fuzzers'
diataxis: How-to Guide
domain: security-privacy
topic: fuzzing
source: 'arXiv: SWE-Fuzz: Coding Agents Are Autonomous Software Fuzzers (arXiv:2612.11350)'
source_url: https://arxiv.org/abs/2612.11350
date: 2026-12-08
keywords:
- knowledge-base
- fuzzing
- security-privacy
- how-to
---
# SWE-Fuzz: Coding Agents Are Autonomous Software Fuzzers

## Goal
Run **fully autonomous, coverage-guided fuzzing** on a real codebase using only an off-the-shelf coding agent (Codex CLI, Claude Code) — no AFL-style engine, no custom fuzzing workflow beyond a thin feedback loop. This is the procedure described by Nam et al. (UIUC/Fudan; 25 pp.), validated on 12 real-world systems (LLVM, GCC, PHP, SQLite, OpenSSL, FFmpeg, …), where it beat developer tests and all studied fuzzers (traditional, LLM-based, agentic), found **339 previously unknown bugs** (126 reported, 120 maintainer-confirmed, 96 already fixed), and covered **38.5% more branches** than accumulated developer tests on million-LOC whole programs.

## Prerequisites
- A coding agent CLI usable non-interactively (e.g. Codex CLI or Claude Code).
- A buildable target (module or whole program) with a **coverage instrumentation** setup (e.g. source-based coverage: `-fprofile-instr-generate -fcoverage-mapping` for LLVM-based, or gcov/lcov for GCC builds).
- A harness/executable the agent can invoke with inputs.

## Steps
1. **Instrument the target for coverage** and produce a per-run coverage report (branch-level) for the module under test.
2. **Seed the agent session**: give it the module under test, the build commands, the harness, and the current coverage report.
3. **Exploration rounds**: let the coding agent autonomously write inputs/harness tweaks and execute them; after each round, compute the coverage delta and feed it back. The agent uses the per-round coverage feedback to choose **additional code regions to explore** in the next round.
4. **Detect plateau**: monitor per-round coverage gains; when gains level off, **switch to targeted sessions** — start fresh agent sessions aimed *directly at the remaining hard-to-cover code regions* (name the uncovered functions/branches in the prompt).
5. **Triage findings**: crashes/hangs found by the agent are minimized by the agent itself; verify reproducibility before reporting (see vault `how-to-reproshift-cross-version-crash-reproducer-migration.md` for cross-version reproduction).

## Why It Works (per the paper)
The loop reduces fuzzing to what coding agents already do well: read code, hypothesize what input reaches a branch, write the input, run it, read the feedback. Traditional engines contribute coverage *accounting*, not intelligence — so removing the AFL-style engine removes its blind spots (seed-format sensitivity, mutation-based exploration) instead of adding new ones.

## Gotchas
- Coverage instrumentation quality sets the ceiling — the agent can only chase branches it can see in the report.
- Targeted sessions matter: the paper credits the plateau→targeted-phase switch with attacking "hard-to-cover" regions that plateau exploration abandons.
- The comparison baselines include developer tests accumulated over years; whole-program runs on GCC-scale code are feasible but expensive in agent tokens/time — budget per-module runs first (the 12-system evaluation was module-level).

## Relevance to Our Domain
Turns every coding-agent license into a fuzzing farm for supply-chain triage of our dependencies (OpenSSL, SQLite, parsers in our stack). The recipe needs no new infrastructure — coverage tooling plus a coding agent CLI — making it the cheapest entry point to agentic security testing we have on file.

## References
- Paper: https://arxiv.org/abs/2612.11350 (cs.SE, cs.AI, cs.CR)
- Related in vault: `security-privacy/fuzzing/INDEX.md`, `how-to-reproshift-cross-version-crash-reproducer-migration.md`, `howto-build-asan-fuzz-harness-for-your-parser.md`

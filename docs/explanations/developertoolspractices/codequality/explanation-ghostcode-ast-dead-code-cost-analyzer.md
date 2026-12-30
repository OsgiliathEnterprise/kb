---
title: 'GhostCode: Pricing Dead Code with AST Graphs, Confidence Scorers, and Auto-PRs'
diataxis: Explanation
domain: developer-tools-practices
topic: code-quality
source: 'DEV.to Tech News: I priced my own dead code and got a $775 bill'
source_url: https://dev.to/muhammad_abdullahshah_96/i-priced-my-own-dead-code-and-got-a-75-bill-162
date: 2026-12-30
keywords:
- knowledge-base
- code-quality
- developer-tools-practices
- explanations
---
# GhostCode: Pricing Dead Code with AST Graphs, Confidence Scorers, and Auto-PRs

Dead code is usually treated as a vibe — "we should clean this up sometime." **GhostCode** turns it into a P&L line item: a dead-code analyzer that **reads your AST instead of guessing from text**, prices the dead lines, and opens deletion PRs for you. The author's first scan was of their own repo: **35 files, 2,317 lines** → **10 ghost files, 21 ghost symbols, three unknown circular-import chains**, total **$775.49 of annual maintenance burn**.

## The four layers

![GhostCode analysis pipeline](ghostcode-pipeline.svg)

1. **Ingestion — tree-sitter.** Parse Python and JS/TS into **real ASTs** with [tree-sitter](https://tree-sitter.github.io/). No regex guessing, no string-matching for "import". If the parser can't see the symbol, it doesn't count. (Regex-based "unused code" tools lie the moment a dynamic import shows up.)
2. **Graph — NetworkX.** Everything becomes a graph: files, functions, classes, imports. A **candidate ghost node** has zero incoming edges after entry-point analysis — nothing calls it, nothing imports it, nothing references it. This is a falsifiable candidate signal, not infallible proof: dynamic behavior and framework entry points must be considered before deletion.
3. **Scorers.** Three of them:
   - **Dead-code scorer** — how confident are we this is actually dead (deletion confidence).
   - **Debt scorer** — how tangled is the code that *is* alive (circular imports, complexity hotspots).
   - **Cost scorer** — **dead LOC × $0.50, scaled by cyclomatic complexity**. A simple dead utility is cheap; dead code wrapped in nested conditionals that future-you has to read is expensive. The $0.50 number is deliberately crude on purpose — a precise-but-wrong number is worse than a crude-but-directional one.
4. **Dashboard + auto-PR.** A **Next.js** dashboard over a **FastAPI** API (Docker, deployed on Render), and **PyGithub** opens the deletion PRs for you.

## Source-reported dogfooding results

The source article reports running GhostCode on the author's own repo (35 files / 2,317 lines): 10 ghost files, 21 ghost symbols, and three circular-import chains nobody knew about. It describes one "keeping in case I need it later" helper module with **zero incoming edges from day one**, followed by a deletion PR with **91/91 tests green** and 10 fewer files. These are source-reported results, not an independent benchmark; the repository's CASE_STUDY and regression tests provide the fuller account.

## The pattern worth stealing

- **Start with tree-sitter, not regex.** AST visibility is the difference between "looks unused" and "provably unreferenced".
- **Treat zero incoming edges as a candidate signal**, then validate entry points and dynamic behavior before declaring code dead.
- **Price it crudely, early.** "$0.50/line scaled by complexity" turned "should we clean this up" into "this file costs $120 a year to keep" — a decision, not a feeling.
- **Run it in CI** so the graveyard doesn't grow back (the analyzer now runs in CI on the author's repo).
- **Auto-PR, not auto-delete.** Human review on the deletion PR keeps the blast radius small; 91/91 green tests after the deletion is the acceptance gate.

## Verified repository scope and safety constraints

The [GhostCode repository README](https://github.com/abdullah129026/ghostcode) adds important limits to the source article's summary:

- v1 analyzes **Python and JavaScript/TypeScript** repositories hosted on **public GitHub**; private-repository OAuth, incremental analysis, IDE plugins, and monorepo-aware analysis are not supported.
- Entry-point analysis (tests, `__main__` guards, and framework conventions) is used to distinguish real entry points from ghosts, so a zero-incoming-edge heuristic should not be treated as infallible proof of dead code.
- Auto-PR deletion is deliberately narrow: it deletes **whole files only**, only **LOW-risk** findings, and only after the test suite passes in a sandboxed run. Individual symbols are never auto-deleted.
- The cost model is heuristic (`LOC × $0.50 × complexity`) with parameters externalized and recorded in the report; it is not a measured accounting of maintenance cost.

These constraints should be preserved when using the note as an implementation guide rather than treating the auto-PR feature as unrestricted automation.

## References

- [I priced my own dead code and got a $775 bill (DEV.to source article)](https://dev.to/muhammad_abdullahshah_96/i-priced-my-own-dead-code-and-got-a-75-bill-162)
- [GhostCode repository (github.com/abdullah129026/ghostcode)](https://github.com/abdullah129026/ghostcode) — AST-based dependency graph analysis, maintenance-cost estimation, and sandboxed safe-removal PRs; see README scope and v1 limitations.
- [GhostCode CASE_STUDY.md](https://github.com/abdullah129026/ghostcode/blob/main/CASE_STUDY.md) — dogfood run and false-positive regression cases.

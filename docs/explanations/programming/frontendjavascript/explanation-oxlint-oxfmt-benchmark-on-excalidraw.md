---
title: 'Oxlint and Oxfmt vs ESLint and Prettier: a Real-Codebase Benchmark and Migration
  Reality Check'
diataxis: Explanation
domain: programming
topic: frontend-javascript
source: DEV.to Tech News
source_url: https://dev.to/thereleasedesk/we-let-oxlint-loose-on-a-real-react-codebase-the-speed-wasnt-the-surprise-1gl9
date: 2026-12-22
keywords:
- knowledge-base
- frontend-javascript
- programming
- explanations
---
# Oxlint and Oxfmt vs ESLint and Prettier: a Real-Codebase Benchmark and Migration Reality Check

Case study from a team that ran the Oxc project's Rust-based linter (**Oxlint**) and formatter (**Oxfmt**) against **Excalidraw** — a large open-source React + TypeScript codebase (710 JS/TS files) still on **ESLint 7 with Create React App rules** and **Prettier 2.6 running inside ESLint as a plugin**. Machine: ordinary laptop (Ryzen 5 5600H, 12 threads, 15 GB RAM). Each command: 1 warm-up + 3 timed runs, median reported.

## Benchmark results

| What was run | Time |
| --- | --- |
| ESLint + Prettier plugin (Excalidraw's shipped setup) | 60.2 s |
| ESLint with the Prettier rule switched off | 50.7 s |
| Prettier 2.6 `--check` alone | 15.3 s |
| Oxlint with Excalidraw's rules ported | 1.5 s |
| Oxfmt `--check` | 0.41 s |

The full check went from ~1 minute to ~2 seconds (~30x). That is real but well short of the "50–100x faster than ESLint" headline — every rule/plugin switched on costs time. Oxlint with zero config took 0.46 s; with React, import, and accessibility rules on, 1.3–1.5 s.

**Bonus finding:** the Prettier-inside-ESLint plugin alone cost ~10 s per run. Even without switching tools, splitting Prettier out of ESLint recovers that today.

## The part nobody puts in the benchmark

Speed was the easy part. ESLint reported **0 warnings**; Oxlint with the same rules ported reported **435 warnings and 1 error** — and none of it meant Oxlint found 435 missed bugs:

- **145** were unused variables/parameters: Oxlint's version of the rule is stricter by default.
- **48 of 50** "number loses precision" warnings came from a single file: a table of 40-digit math constants written that way on purpose.
- **The 1 error** was a `target="_blank"` link that already had `rel="noopener"`, built from a template string — a case Excalidraw had already told ESLint to skip.

The genuinely useful findings: Oxlint's React rules flagged **22 places calling `setState` directly inside an effect** (newer React guidance says compute during render instead) and **10 `async` Promise executors** — things ESLint 7's old rules simply don't know about.

Takeaway: *the speed is free; the rule review is the real work.* First 2 seconds: "wow." Next 20 minutes: "which of these are real?" Next week: "who decides which rules we actually want?"

## What didn't move over

Three of Excalidraw's custom rules have no built-in Oxlint version:

1. `no-restricted-syntax` — used to forbid plain text in JSX (force `t(...)` for i18n). A real guard you'd lose.
2. `import/order` — Oxfmt can sort imports instead, but that's a formatting change, not a lint error.
3. `dot-notation` — minor.

Escapes: Oxlint's **JS plugin support** (load the original ESLint plugin through Oxlint — still **alpha**) or the official "run both" setup: `oxlint && eslint`. The official announcement also provides **`oxlint-plugin-eslint`** to run ESLint built-in rules as an Oxlint JS plugin. When keeping ESLint alongside Oxfmt, use **`eslint-config-prettier`** — a config that disables styling rules, not an additional lint-rule plugin — to avoid formatter/linter conflicts.

**Migration tooling trap:** `@oxlint/migrate` only reads **ESLint v9/v10 "flat" configs**. Excalidraw still used the legacy `.eslintrc.json`, so its config had to be ported by hand. If your project is on ESLint 8 or older, budget time for manual porting.

## The formatter is the easy win

Oxfmt ships its own migration command that worked on the first try:

```bash
npx oxfmt --migrate=prettier
```

It even caught a trap: **Oxfmt's default line width is 100, Prettier's is 80** — the tool kept Excalidraw at 80. Oxfmt wanted to reformat 102 files (+1,163 / −1,092 lines); Prettier 3 wants 126 files in the same repo, and every one of Oxfmt's 102 was also on Prettier 3's list. The churn comes from leaving Prettier 2's old style, not from Oxfmt being strange — you'd pay it either way.

Bonus: Prettier 2.6 couldn't even parse one of Excalidraw's TypeScript files (newer generic syntax) — the team had added a "skip Prettier here" comment above it. Oxfmt read it fine.

## Official migration guardrails (verified 2026-12-21)

The current Oxfmt migration guide adds several constraints that matter in real repositories:

- Oxfmt's output is closest to **Prettier v3.10.1**; upgrading Prettier first is optional but minimizes differences.
- **Prettier plugins are not supported** (some popular plugins have native equivalents), and some options are unsupported. The beta announcement's "100% Prettier compatibility" refers to JavaScript/TypeScript conformance tests, not universal plugin compatibility.
- Configuration migration reads Prettier-compatible JSON/JS/TS configs, but **YAML, JSON5 and TOML configs are not supported**. Nested configs are not searched, so run migration in each directory that has a Prettier config and review warnings.
- If `printWidth` is not specified, migration sets it to **80** to preserve Prettier's default; otherwise Oxfmt's own default is 100.

The official Oxlint JS-plugin announcement provides a useful plugin-heavy counterpoint to the Excalidraw zero/low-plugin numbers: on Node.js's 6,298-file repository with 98 JavaScript lint rules, ESLint took **1m43s** and Oxlint took **21s** (**4.8×**), not the headline 50–100×. The same announcement lists remaining limitations: no custom type-aware rules, limited support for some frontend custom file formats, and known Windows out-of-memory issues. Treat the Excalidraw timings as a case study, not a universal migration estimate.

## Practical conclusion

- If you only want the win today: move Prettier out of ESLint (saves ~10 s here) — no tool switch.
- If you switch: expect the speed gain (~30x on this codebase), but budget real time for **rule review** (stricter defaults, false positives from numeric-precision checks, template-string blind spots) and **manual config porting** if you're below ESLint 9 flat config.
- Formatter migration (`npx oxfmt --migrate=prettier`) is the low-risk part; line-width defaults differ (100 vs 80), so verify before accepting churn.

## Maturity check

The official February 2026 announcement introduced Oxfmt as **beta**, with JavaScript/TypeScript conformance coverage and additional file formats; its roadmap still included Prettier plugin support. The current migration guide is therefore the better source for compatibility decisions than the headline benchmark. The official March 2026 announcement introduced Oxlint JS plugins as **alpha**, with broad ESLint API coverage but the limitations listed above. Budget for rule review, plugin review and manual config porting rather than assuming a drop-in migration.

## References

- [We let Oxlint loose on a real React codebase. The speed wasn't the surprise (DEV.to)](https://dev.to/thereleasedesk/we-let-oxlint-loose-on-a-real-react-codebase-the-speed-wasnt-the-surprise-1gl9)
- [Excalidraw PR #10697: replace ESLint/Prettier with Oxc (contributor-reported benchmarks)](https://github.com/excalidraw/excalidraw/pull/10697)
- [Oxc project (Oxlint / Oxfmt)](https://oxc.rs)
- [Official Oxc benchmarks](https://oxc.rs/docs/guide/benchmarks)
- [Oxfmt: Oxc Formatter Alpha (Oxc blog, 2025-12-01)](https://oxc.rs/blog/2025-12-01-oxfmt-alpha.html)
- [Oxfmt Beta (Oxc blog, 2026-02-24)](https://oxc.rs/blog/2026-02-24-oxfmt-beta)
- [Migrate from Prettier (Oxfmt docs)](https://oxc.rs/docs/guide/usage/formatter/migrate-from-prettier.html)
- [Oxlint JS Plugins Alpha (Oxc blog, 2026-03-11)](https://oxc.rs/blog/2026-03-11-oxlint-js-plugins-alpha)

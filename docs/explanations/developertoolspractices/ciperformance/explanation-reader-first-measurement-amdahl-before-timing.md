---
title: 'Measure the Right Object: Amdahl Ceilings, Reader-First Storage, and Timers
  You Can Trust'
diataxis: Explanation
domain: developer-tools-practices
topic: ci-performance
source: DEV.to Tech News
source_url: https://dev.to/flamehaven01/ai-slop-detector-3231-we-cut-symbol-parsing-by-98-why-couldnt-we-measure-a-speedup-4i2i
date: 2026-12-15
keywords:
- knowledge-base
- ci-performance
- developer-tools-practices
- explanations
---
# Measure the Right Object: Amdahl Ceilings, Reader-First Storage, and Timers You Can Trust

A case study from a week of work on a static analyzer (AI-SLOP Detector 3.23.1, Python tool analyzing JS/TS) that produced three results which *look* contradictory but are each honest — and the measurement discipline that reconciles them: **a 98% cut in calls with no measurable speedup, a file size that was both +23% and +91%, and a shrink that only held because an equivalence argument plus replay said so.** The method is language-independent.

## The three results

1. A JSON artifact the tool writes grew 3.56 MB → 6.81 MB after one feature; released build brought it to 4.17 MB **without changing any answer the reader (`prove`) gets from it**.
2. Re-parse calls to extract function names inside the verification step: **1,911 → 39** (time inside them 6.9–9.1 s → 0.3–0.5 s).
3. End-to-end time of that step: **no change a timer could establish** — four timed comparisons pointed in opposite directions.

## Lesson 1 — Derive persisted storage from its readers

A snapshot (findings + SHA-256 of every file read) gained a JS/TS symbol table: qualified name → `[[first, last, node kind]]`, built by one iterative walk over the tree-sitter tree. First instinct: store the full table for every file with findings (+56% compact, **+91%** in the CLI's `indent=1` format — formatting alone multiplied added bytes by 1.89×).

The fix started by listing the readers. `prove` reads the table in exactly **two** places: `enclosing(spans, line)` (innermost definition holding a line; the sort key `(first, -last)` puts the innermost span last, and an equal-span tie returns `None` → `symbol_ambiguous`) and `spans[name]` (duplicate count + node kind). Nothing else reads it.

That defines what must survive: **every name with at least one definition holding a finding's line — with ALL of its definitions** (dropping a second `save()` that doesn't hold the line would silently turn a duplicated function into a clean single one). A query-preserving projection kept ~a quarter of names: 14,634 → 3,536 names, 25,399 → 7,190 definitions; released snapshot 38.8% smaller, cost now **+17%** vs baseline, not +91%.

The listing exercise also found **a field nobody read**: a `decided` map persisted in the snapshot but only ever used from `prove`'s own re-scan. Two-phase protocol rule: *data phase 2 can recompute for itself has no business in the persisted artifact, however convenient it is to produce both in one pass.* Snapshot call: `names=True, decided=False`; re-scan: `names=False, decided=True`.

## Lesson 2 — Count deterministically; bound before you time

A 98% call-count cut invites the headline "98% faster". It isn't. In the instrumented runs the optimized work was fraction `p ≈ 0.108–0.135` of wall time, so **Amdahl's law caps the best possible speedup at 1/(1−p) ≈ 1.12–1.16×** — while warm runs on a shared machine spread from 44 s to 86 s, several times the largest possible effect. Every timed comparison contradicted the next (one whole series was discarded because a type checker and formatter were running on the same machine).

The honest statement: *fewer calls and less time inside them; end-to-end numbers neither establish a speedup nor a slowdown.* The habit: **write the Amdahl bound down before timing anything.** If the maximum possible effect is smaller than the machine's spread, either control the machine and repeat enough to resolve it, or count deterministic work (calls, bytes, items) and skip the headline.

Same class of error as the +23%/+91% pair: **a size or speed is only meaningful together with *what* was measured and *how*.** Compact single-line JSON vs the file the CLI actually writes (`json.dumps(..., indent=1, ensure_ascii=False)`, UTF-8, LF) are different objects; users get the latter.

## Lesson 3 — Not computing what nobody asks for

The re-scan computed the full name table for every JS/TS file with findings, then `prove` read names only for findings that *disappeared from changed files* — a few dozen files. Released code: compute names lazily when an item asks, memoized per `(file, digest)` for the lifetime of one `prove` call (the digest in the key plus run-scoped lifetime means a stale table cannot outlive its run). Result: 1,911 → 39 calls. Laziness did most of the work; the memo just bounds re-reads of the same file.

## Lesson 4 — Prove nothing changed, three ways

The two-sentence equivalence argument ("kept names keep all definitions, so the list `enclosing` builds is identical, ties included") doesn't prove the *code* implements the argument:

1. **Every line of a purpose-built fixture** — 16 lines packing the awkward cases (class method holding an arrow function, object-literal method shadowing it, two arrows on one line = tie, function declared twice). Assert projection == full table for both reads on every line. Crucially, one assertion checks **the fixture still contains what the test claims** — a fixture that silently lost its duplicate makes every later assertion pass for the wrong reason.
2. **Replay on a real repo** — 4,749 JS/TS findings on a large TypeScript repo got identical answers full vs projected (incl. ambiguous); synthetic edits (remove a line in 43 files, shift lines in 30) produced field-for-field identical `prove` receipts (17 fix candidates / 112 held / 4,628 still present, diff 0).
3. **Mutation testing** — 38 deliberately broken versions (dropped definitions, removed memo, removed duplicate-name check…); all 38 broke at least one test.

## Lesson 5 — Parse counts follow layer boundaries

The snapshot still pays for a **second parse**: the analyzer parses each file for rules, drops the tree at its result-object boundary, then symbol extraction re-reads and re-parses files with findings (8.1 s for 1,723 files: 3.5 s parse + 3.7 s walk). The second parse is *correct* (digest-bound to measured bytes) but architectural: a feature added **beside** an analyzer pays for its own parse. Removing it means the analyzer emits the name table in its own result — which touches the on-disk cache format and needs its own validation. **Which component is allowed to keep the tree decides how often a file is parsed, more than any loop in the code.**

## Transferable checklist

- List every reader of a persisted structure; keep only what its reads can reach — and hunt for fields nobody reads.
- Keep *whole groups* (all definitions of a kept name) when a reader counts duplicates.
- Measure the artifact users actually get, in the exact format it's written.
- Write the Amdahl bound **before** timing; if effect &lt; machine spread, count deterministic work instead.
- Pin behavior with deterministic counters in CI (size, call count on a fixed fixture) so a future un-read field shows up as a failing number.
- Prove shrinking refactors by argument + full-replay + mutation testing, not by a diff review.

## References

- **Original article:** [AI-SLOP Detector 3.23.1: We Cut Symbol Parsing by 98%. Why Couldn't We Measure a Speedup?](https://dev.to/flamehaven01/ai-slop-detector-3231-we-cut-symbol-parsing-by-98-why-couldnt-we-measure-a-speedup-4i2i) — DEV.to Tech News, 2026-12-15
- **Tool source (commit-pinned):** [github.com/flamehaven01/AI-SLOP-Detector](https://github.com/flamehaven01/AI-SLOP-Detector)
- **Amdahl's law background:** explanation-scalability-amdahls-law-and-latency-hiding

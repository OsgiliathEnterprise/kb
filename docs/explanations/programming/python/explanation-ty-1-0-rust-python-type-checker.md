---
title: 'ty 1.0: Astral''''s Rust Python Type Checker — Architecture, Benchmarks, and'
diataxis: Explanation
domain: programming
topic: python
source: HackerNews
source_url: https://astral.sh/blog/ty-1.0
date: 2026-12-18
keywords:
- knowledge-base
- python
- programming
- explanations
---
# ty 1.0: Astral's Rust Python Type Checker — Architecture, Benchmarks, and New Capabilities

Astral (makers of uv and Ruff) shipped **ty 1.0** on 2026-12-01: a Rust-based Python type checker and language server positioned as an alternative to mypy, Pyright, and Pyrefly. It is now the default type checker at OpenAI, covering "many millions of lines" of production Python; their internal migration measured a **median 24× speedup** and a **73% reduction in peak memory**.

## Why it is fast

- Architecture built around **fine-grained incrementality**: live editor updates re-check only what changed, which is why LSP diagnostics after an edit are dramatically faster (fastest on 14 of 17 benchmarked projects; 7.73× Pyrefly, 3.22× Zuban by geometric mean).
- Cold CLI checks: fastest on 16 of 18 ecosystem projects (FastAPI, pandas, PyTorch, Home Assistant, ...); 1.46× faster than Pyrefly and 3.56× faster than Zuban (both Rust) by geometric mean.
- Adoption signal: PyPI downloads grew **29× between October 2025 and October 2026** (1.7M → 49.6M). In a November audit of the 25,000 most-downloaded packages, 11.6% of repos using a type checker used ty (third behind mypy and Pyright); among repos created in the last year it was 22.6%.

## Type system: gradual + set-theoretic typing

On the Python typing conformance suite, ty dropped from 224 false positives / 405 false negatives at Beta to **14 FP / 13 FN** (mypy for comparison: 190 FP / 109 FN). Notable 1.0 capabilities:

- **Bidirectional inference + novel generics solver.** ty infers that a dict literal in a `list[Runner]` context has type `Runner`, then carries it into a sort key to catch a misspelled TypedDict key — with an autocorrect suggestion (`"second"` → `"seconds"`).
- **Conjoined predicate inference.** For `satisfies_all(*predicates: Callable[[T], bool])`, ty infers the intersection requirement `Sized & Iterable[int]` for the combined function, accepting `[1, 2, 3]` and rejecting `iter([1, 2, 3])` (no `__len__`). Mypy infers `Never`; Pyright flags the wrong call; Pyrefly accepts the iterator that fails at runtime.
- **Built-in library support**: Pydantic, Django, pytest, attrs. For Pydantic it understands field aliases (`alias="dry_run"`), strict mode (flags `dry_run="true"` where a bool is required), and conversion of string arguments to `Path`.
- **Opt-in return type inference** (`analysis.return-type-inference = "always"`): narrows the inferred return of unannotated functions using internal checks (e.g., an `hasattr(record, "id")` guard) and carries it to callers.

## Diagnostics and migration tooling

- Cross-file causal diagnostics: a warning can point at the *cause* in another location/annotation (e.g., `tuple[int]` means exactly one element → `if self.scores:` is always truthy → `return None` unreachable; suggests `tuple[int, ...]`).
- **`ty check --fix`** applies safe fixes automatically (e.g., removing a redundant `typing.cast(int, ...)` while preserving operator-precedence parentheses).
- Migration: `ty check --add-ignore` adds suppression comments in one pass; alternatively configure a diagnostic baseline.
- Strictness knobs beyond mypy's strict mode: `analysis.strict-generic-narrowing = true` (flags attribute access on items narrowed to `object`) and `--warn unsound-return` (catches returning `list[Any]` where `list[str]` is promised — e.g., `sqlite3 fetchall()` rows that are tuples).

## Installing and using

```bash
uv tool install ty@latest      # or via the VS Code extension (astral-sh.ty)

ty check path/to/project       # run the checker
ty check --fix file.py         # apply safe auto-fixes
ty check --add-ignore          # bulk-suppress existing diagnostics when migrating
ty check -c 'analysis.return-type-inference="always"' logs.py
```

## What's next (per Astral)

Type-aware linting, dead-code elimination, unused dependency analysis, and type-aware test selection — all built on the incremental type engine.

## Post-1.0 releases

**ty 1.1.0** shipped on 2026-12-03, two days after 1.0 — a bug-fix release with no new features. Notable fixes: Django `pk` and relation `<field>_id` type inference (including `to_field` pointing at another relation), preserving `NewType` through protocols whose methods return `Self` (e.g. `ExitStack.enter_context`) and through class-wrapping `NewType`s, enum member `name`/`value` inference using Python's override rules, reporting `cyclic-class-definition` for every class in an overlapping inheritance cycle regardless of base order, and no longer crashing on an IPython escape command (`!pwd`) where a type is expected in a notebook.

**Release cadence since:** 1.0 (2026-12-01) → **1.5.0 (2026-12-17, latest)** — roughly a release every 1–3 days in the first weeks post-1.0, mirroring Ruff's cadence (ty ships in the same repo/infra as Ruff; PRs reference `astral-sh/ruff`).

**ty 1.5.0 highlights (verified 2026-12-18):**
- *Semantic correctness:* Pydantic models are now treated as **unhashable by default** (catches passing a mutable model where `Hashable` is required; frozen models and subclasses with their own `__hash__` are exempt); `{**data}` value inference from closed `TypedDict` declared fields (optional fields + Typed extra items included); unconditional `sys.exit()` no longer poisons earlier exports as `Never` for importers; consistent overload resolution when the same unpacked tuple parameter starts at different positions.
- *Performance:* imports check faster when dependencies use wildcard imports with a literal `__all__` (export list read without parsing the whole module — helps with e.g. Transformers); Salsa bumped to **0.29.0** (faster cached type-lookup, fixes an incremental-analysis race); many call/overload/literal-inference fast paths.
- *LSP:* faster auto-import completions on short queries in re-export-heavy packages, faster Go-to-Definition/Find-References for overloaded calls, LSP stays responsive when a directory is deleted mid-diagnostics; trailing `# ty: ignore` in PEP 723 metadata no longer silences diagnostics for the whole script.

## References

- [ty 1.0 announcement (Astral blog, 2026-12-01)](https://astral.sh/blog/ty-1.0)
- [ty releases (GitHub — includes 1.1.0, 2026-12-03)](https://github.com/astral-sh/ty/releases)
- [ty documentation](https://docs.astral.sh/ty/)
- [ty on GitHub](https://github.com/astral-sh/ty)

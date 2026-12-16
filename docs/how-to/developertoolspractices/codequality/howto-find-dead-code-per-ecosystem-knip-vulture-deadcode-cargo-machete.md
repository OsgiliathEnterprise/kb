---
title: How to Find Dead Code in a Repository (Knip, vulture, deadcode, cargo-machete,
  and Safe Deletion Order)
diataxis: How-to Guide
domain: developer-tools-practices
topic: code-quality
source: DEV.to Tech News
source_url: https://dev.to/repowise/how-to-find-dead-code-in-your-repository-3ehe
date: 2026-12-16
keywords:
- knowledge-base
- code-quality
- developer-tools-practices
- how-to
---
# How to Find Dead Code in a Repository

**Dead code is valid code that no entry point reaches.** It comes in three kinds, each needing a different check — and each ecosystem has one community-standard tool for it. This note is the command-per-language reference plus the safe deletion procedure.

## The three kinds of dead code

| Kind | What it is | How it is found |
| --- | --- | --- |
| Unreachable file | No file imports it, and it is not an entry point | Graph traversal from entry points |
| Unused export | A public symbol no import, call, inheritance or type reference reaches | Cross-reference each export against its importers |
| Unused dependency | A declared package or crate nothing imports | Compare the manifest against the imports |

(Unreachable *branches* — `if (false)`, code after `return` — are a fourth kind that compilers and linters already flag.)

**Grep is not a substitute for any of these checks**: it misses dynamic imports and re-exports through barrel files, and counts a comment or a test name as proof of use.

## Step 1 — Run the standard tool for your ecosystem

| Ecosystem | Tool | Command | Finds |
| --- | --- | --- | --- |
| JavaScript / TypeScript | [Knip](https://knip.dev/) | `npx knip` | Unused files, exports and dependencies |
| Python | [vulture](https://github.com/jendrikseipp/vulture) | `vulture src/ --min-confidence 80` | Unused functions, classes, variables, imports |
| Go | [deadcode](https://go.dev/blog/deadcode) | `deadcode ./...` | Functions no execution from `main` reaches |
| Rust (code) | rustc `dead_code` lint | `cargo build` | Unused private items (on by default) |
| Rust (dependencies) | [cargo-machete](https://github.com/bnjbvr/cargo-machete) | `cargo machete` | Crates in `Cargo.toml` nothing references |

### JavaScript / TypeScript: Knip

```bash
npx knip                 # unused files, exports, dependencies
npx knip --production    # only code reachable from production entry points
```

Knip ships 190+ plugins (Next.js, Vite, Vitest, Jest, ESLint, Storybook…) that teach it each framework's entry points; production mode ignores tests and config. `ts-prune` still exists for unused-exports-only, but Knip covers that job plus files and dependencies.

### Python: vulture

```bash
pip install vulture
vulture src/ --min-confidence 80
vulture src/ --make-whitelist > whitelist.py   # record known false positives
```

vulture walks the AST and assigns a confidence per finding: 100% for unused arguments and unreachable code, 90% for imports, 60% for functions/classes/attributes/variables that dynamic code *might* reach. Raising `--min-confidence` to 80 hides the 60% tier where most dynamic-code false positives sit. Settings live under `[tool.vulture]` in `pyproject.toml`.

### Go: deadcode

```bash
go install golang.org/x/tools/cmd/deadcode@latest
deadcode ./...
deadcode -test ./...                                    # count tests as entry points (libraries)
deadcode -whylive=example.com/greet.hello ./...         # show the call path that keeps it live
```

The official tool uses **Rapid Type Analysis** from `main` and package initializers, following both direct calls and interface method calls — when it reports a function, no execution of the program reaches it.

### Rust: rustc + cargo-machete

`cargo build` already warns about unused private items (the `dead_code` lint is warn-by-default). `cargo machete` exits 1 when it finds an unused crate, which makes it a ready CI gate; crates used only by generated code go under `[package.metadata.cargo-machete]` with `ignored = [...]`.

## Step 2 — Read confidence before deleting

A flat "unused" list is not safe to act on; a score with its evidence is. The key mental model (as implemented by [GhostCode](../../../explanations/developertoolspractices/codequality/explanation-ghostcode-ast-dead-code-cost-analyzer.md), repowise, and vulture's tiers):

- Rank findings by confidence and **delete the strongest tier first, in small PRs**, after a full test run.
- Unreachable files untouched in git for a year+ are stronger candidates than files still receiving commits; brand-new files score lower (often unfinished, not dead).
- Deprecated symbols and published-library exports deserve a floor penalty, not deletion.

## Step 3 — Know the false-positive classes before touching anything

1. **Reflection / string dispatch** — `Class.forName()`, `ServiceLoader.load()`, Ruby `const_get`, handler registries in dicts or YAML. A cluster of findings sharing a naming pattern (`*Handler`, `*Plugin`) usually means dispatch, not death.
2. **Public APIs** — a published library's exports have no importer *inside* the repo; callers live in other people's code. Check download stats or dependents first (in Knip, tag such exports `@public`).
3. **Framework entry points** — routes, CLI commands, serverless handlers, Celery tasks, pytest fixtures are called by the framework, not your code. A whole directory lighting up as unreachable = an entry point the tool didn't recognise.
4. **Barrel files** — symbols re-exported through `index.ts` for external callers can surface as unused even when the barrel itself is exempt.
5. **Test-only use** — most tools count a test import as a real consumer, so a function only its tests call is never reported. Production **coverage data** is the way to find code that ships but never runs.

## Which tool when

Single-language repo → use the ecosystem tool (Knip for TS, vulture for Python, official Go/Rust tooling). Polyglot/monorepo → a cross-language graph pass (the article's author-built `repowise dead-code` runs 29 languages with git-history-aware confidence; disclosed vendor source — the per-ecosystem commands above stand on their own). Static tools can only ever show that *nothing imports* a symbol, not that *nothing loads* it — treat all output as candidates.

## See also

- [GhostCode: Pricing Dead Code with AST Graphs, Confidence Scorers, and Auto-PRs](../../../explanations/developertoolspractices/codequality/explanation-ghostcode-ast-dead-code-cost-analyzer.md)

## References

- [How to find dead code in your repository — DEV.to (repowise blog, 2026-12-16)](https://dev.to/repowise/how-to-find-dead-code-in-your-repository-3ehe)
- [Knip documentation](https://knip.dev/)
- [vulture on GitHub](https://github.com/jendrikseipp/vulture)
- [Go blog: deadcode](https://go.dev/blog/deadcode)
- [cargo-machete on GitHub](https://github.com/bnjbvr/cargo-machete)

---
title: 'Parrot: Diff-Scoped Static and Mutation Test Auditing'
diataxis: How-to Guide
domain: developer-tools-practices
topic: verification-evaluation
source: HackerNews
source_url: https://github.com/ghassan-gaidi/parrot
date: '2026-12-27'
keywords:
- knowledge-base
- verification-evaluation
- developer-tools-practices
- how-to
---
# Parrot: Diff-Scoped Static and Mutation Test Auditing

Parrot is a local-first Rust CLI described by its README for TypeScript/JavaScript, Python, and Rust projects. It audits only tests and production lines touched by a Git diff, combining static checks with mutation testing. The source supports Vitest or Jest, pytest, and `cargo test`; it does not install or replace the project's test runner.

![Parrot diff-scoped audit pipeline](parrot-pipeline.svg)

## Install

The README lists these package-based options:

```bash
cargo install --locked parrot-audit
# or, where cargo-binstall is available:
cargo binstall parrot-audit
```

Building from source requires Rust 1.90 or newer:

```bash
git clone https://github.com/ghassan-gaidi/parrot.git
cd parrot && cargo install --path .
```

## Run a local audit

```bash
cd /path/to/your/project
parrot                              # working tree against HEAD
parrot check --static-only          # static checks without running tests
parrot diff main..HEAD --dry-run    # inspect the mutant plan
parrot diff main..HEAD --fail-on-survivors
```

Useful controls include `--full-suite`, `--max-mutants N` (documented default: 25), `--format json`, and `--format sarif`. Survivors are repeated once to reduce false reports from flaky passes.

## Additional verified CLI capabilities

The README also documents `parrot --tui`, `parrot mcp`, `parrot install-agent`, `--format github`, baseline/ignore workflows, and an install script for Linux, macOS, and Windows. These are optional integrations; verify release compatibility before using them as CI or agent gates.

## Configure noise and CI behavior

A repository-local `.parrot.toml` can disable selected rules, ignore paths, enable incremental caching, and narrow test selection:

```toml
fail_on = "errors"
ignore_paths = ["vendor/**"]
assertion_helpers = ["verify*"]
cache = true
test_selection = true

[rules]
PAR002 = "off"
```

For CI, the README's GitHub Action example uses `--static-only --report-only` for a fast trial. Remove `--static-only` to run mutation testing, and add `--fail-on-survivors` when surviving mutants should fail the check. Output can be uploaded as SARIF or written as JSON, Markdown, HTML, or a pull-request comment.

> The commands and options above come from the project README, including sample output labeled Parrot 1.2.0. They were not executed in this research run; verify the current release and test them in a disposable repository before making them a blocking CI gate.

## References

- [Parrot repository and README](https://github.com/ghassan-gaidi/parrot)
- [Parrot documentation site](https://ghassan-gaidi.github.io/parrot/)

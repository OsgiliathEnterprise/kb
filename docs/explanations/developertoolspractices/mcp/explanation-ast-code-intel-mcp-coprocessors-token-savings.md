---
title: 'Deterministic AST MCP Coprocessors: Cutting Agent Input Tokens 60-98% Instead
  of Running a Local LLM Coder'
diataxis: Explanation
domain: developer-tools-practices
topic: mcp
source: DEV.to Tech News
source_url: https://dev.to/edilton_andradeclarck_/dont-run-a-small-local-llm-coder-how-124-mb-of-ast-mcp-containers-cut-input-tokens-by-60-98-2lpf
date: 2026-12-19
keywords:
- knowledge-base
- mcp
- developer-tools-practices
- explanations
---
# Deterministic AST MCP Coprocessors: Cutting Agent Input Tokens 60–98% Instead of Running a Local LLM Coder

The usual advice for a developer laptop (16 GB RAM, 8 GB VRAM) is to run a small quantized 7B/8B coding LLM in Docker and delegate tasks to it over MCP. The author's audit of real multi-agent sessions found the opposite: the token furnace is **not code generation** but **perception and verification noise** — raw `read_file`/`grep`/TAP-log output that compounds quadratically across turns. The alternative pattern: keep reasoning and synthesis on the frontier model, and offload *structural perception* to deterministic CPU-only tools that return compact JSON. Two always-warm Docker MCP coprocessors (`py-code-intel`, 52.8 MiB; `js-code-intel`, 70.8 MiB — 123.6 MiB combined, 0% GPU) serve three agents simultaneously. See the companion diagram [ast-code-intel-mcp-coprocessors.excalidraw](ast-code-intel-mcp-coprocessors.svg).

## Why the local small coder backfires ("token boomerang")

1. **Prompt overhead** — to make a 7B model with an 8k–16k window succeed, the frontier orchestrator must write a surgical, exhaustive spec: nearly as many expensive output tokens on the delegation prompt as on calling `edit_file` directly.
2. **Correction loops** — subtle regressions (type invariants, transaction boundaries, global browser state) force 2–3 extra audit-and-fix turns.
3. **Hardware contention** — 5–7 GB VRAM + 4–6 GB WSL2 RAM starves headless browser tests and build containers.

## The hidden quadratic context tax, O(N²)

Agent loops are stateless across turns: every tool output from Turn 1 is *resent and reprocessed* on every subsequent turn. One raw read of a 4,718-line file injects ~59,450 tokens; a grep pass over a repo containing a 2.77 MB generated bundle adds ~25,000 more — every later turn carries that ~85k-token anchor, so a 10-turn task burns **700,000+ cumulative input tokens**. Beyond cost, this triggers attention dilution ("Lost in the Middle"): keeping working context at 15k–30k high-signal tokens measurably improves first-pass quality.

## Architecture: two containers, three agents, zero GPU

Both services expose **MCP stdio** (`docker exec -i`), **MCP Streamable HTTP** (`/mcp`), and a mirrored **FastAPI REST/OpenAPI** interface on localhost. Parsers are deterministic C/Rust: `CPython ast`, Tree-sitter, Ruff, Basedpyright, Vulture, Bandit, Rope for Python; Tree-sitter (JS/TS/HTML/GLSL), `node --check`, Biome for JavaScript. Each container exposes 8–9 focused tools: workspace map, file **skeleton/outline** (~95–98% smaller than `read_file`), **surgical symbol read**, AST-verified **find-references** (zero hits in comments/strings), reverse-dependency **blast-radius BFS**, static-diagnosis gate (parallel linters → one severity-sorted JSON array), sandboxed test runner, and multi-file AST rename with `dry_run` diff.

### Measured payload reductions (production repo: 47k Python LOC + 3.33 MB JS)

| Operation | Raw flow | MCP tool | Reduction |
|---|---|---|---|
| Outline `physics.py` (1,674 lines) | ~19,676 tok | 583 tok (`py_outline`) | −97.0% |
| Read one function in 948-line file | ~9,743 tok | 170 tok (`py_read_symbol`) | −98.3% |
| Outline 4,718-line IIFE-wrapped WebGL2 module | ~59,450 tok | 1,842 tok (`js_outline`) | −96.9% |
| Cross-ref all HTTP + WebSocket types | 150k+ tok over 6+ turns | 4,476 tok, 1 turn | ~−97% |
| Run 38 integration tests | 2,800–4,500 tok TAP noise | **28 tok** JSON summary | −99.0% |

Cumulative 5-turn maintenance loop: ~90,386 → ~4,066 tokens (−95.5% targeted; 45–65% net on mixed sessions). Because output tokens cost 5–6× input, the ~15–20% of savings on output/thinking tokens drives ~35–45% of dollar savings; on flat-rate subscriptions the same compute reduction translates directly into more work per rate-limit window.

## Four production pitfalls that toy AST wrappers miss

1. **Top-level IIFEs / concatenated browser globals** — 34 client scripts wrapped in `(function (root) {...})(globalThis)` look like *one anonymous expression* to a naive walker. `js_outline` unwraps IIFEs, recurses into entry closures, extracts GLSL template literals + uniforms; `js_impact_graph` builds a hybrid graph of ESM/CJS edges **plus** `root.<Namespace>` provider/consumer edges, warning when a client edit requires a bundle rebuild.
2. **2,700-line `<script>` blocks inside HTML** — masking everything outside `<script>` bodies into *newline-preserving spaces* keeps byte offsets and line numbers identical to the original file, so Tree-sitter parses in ~3 ms and reported spans match real HTML lines for subsequent edits.
3. **Generated-bundle traps and test-log floods** — build outputs are fingerprinted and excluded (listed under `skipped_generated_bundles`); a ~45-line custom `node --test` reporter intercepts structured `test:pass`/`test:fail` events and emits one JSON line instead of TAP noise.
4. **Cross-OS paths, stdio safety, secret blocking** — Windows↔Linux path mapping for bind-mounted workspaces, strict stdout-only MCP stdio, and metrics (tokens returned vs. baseline from `stat().st_size`) recorded in SQLite WAL mode.

## When NOT to use the pattern

- **Greenfield generation**: output tokens for synthesizing new code dominate; savings drop to 15–25% (mainly the final diagnose + test pass).
- **Real-GPU/browser visual E2E**: headless CPU containers cover AST/typecheck/unit suites; WebGL2 rendering audits (Playwright + Chromium on host GPU) stay on the host.

## Related notes

- [explanation-mcp-context-tax-tool-schema-tokens.md](explanation-mcp-context-tax-tool-schema-tokens.md) — where MCP token overhead comes from
- [explanation-mcp-code-mode-context-engineering.md](explanation-mcp-code-mode-context-engineering.md) — code-mode as another context-compaction strategy
- [explanation-tool-descriptions-are-the-contract.md](explanation-tool-descriptions-are-the-contract.md) — designing tool surfaces agents can trust

## References

- [Don't Run a Small Local LLM Coder: How 124 MB of AST MCP Containers Cut Input Tokens by 60-98% — DEV.to (Edilton Andrade)](https://dev.to/edilton_andradeclarck_/dont-run-a-small-local-llm-coder-how-124-mb-of-ast-mcp-containers-cut-input-tokens-by-60-98-2lpf)
- [Tree-sitter parsing library](https://tree-sitter.github.io/tree-sitter/)
- [Model Context Protocol specification](https://modelcontextprotocol.io/)

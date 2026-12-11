---
title: 'Claude Code 2.1.339 Compiles Ahead of Time with Bun: Beating a Rust Rewrite
  by Rewriting JS''s Compiler Instead'
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: TheNewStack
source_url: https://thenewstack.io/claude-code-bun-aot/
date: '2026-12-11'
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# Claude Code Goes Ahead-of-Time: Rewriting the Compiler Instead of the Language

## What happened

Claude Code **v2.1.339** (preview, Dec 2026) compiles all its platform binaries **ahead of time with Bun's experimental AOT compiler**. No Rust rewrite, no refactor of Claude Code or any npm package (Jarred Summer: "we didn't have to refactor Claude Code or rewrite any npm packages or libraries"). Anthropic acquired Bun in **Dec 2025** as part of hitting the $1B Claude Code milestone; this is the first flagship integration. The AOT compiler is **not in stable Bun v1.4.5** — try it via `@anthropic-ai/claude-code@next`; Anthropic: "We don't have dates to share for either one."

Sumner's framing of the strategic bet:

> "Instead of you rewriting in Rust, we rewrote JavaScript's compiler to emit native code ahead of time."

Contrast: GitHub moved the Copilot CLI agent runtime to >800,000 lines of Rust (Sept 2026) — the industry-default answer to "the Node CLI is too heavy" that Anthropic bypassed entirely.

## The numbers

Official (Sumner on X, Dec 8, 2026): **-40% memory, -40% CPU, +20% startup speed, -22% binary size**. TNS separately reports Anthropic's testing as 47% less memory on macOS and 50% faster startup on Linux. Earlier X preview (Sept 29): 24% faster startup, 48% lower memory, 46% lower CPU — but **nearly 2x *larger* binary**; by Oct 23 Sumner was targeting "2–3x less memory + CPU & a slightly smaller binary", and the shipped build is the turnaround (binary now smaller than the JIT build). Bun docs add an independent data point from an unnamed large CLI: cold start 1.67s → 0.69s, memory at startup down 66 MB.

TheNewStack's own Linux measurements, 2.1.337 (JIT) → 2.1.339 (AOT):

| Scenario | Wall time | CPU time | Memory |
|---|---|---|---|
| Interactive welcome screen | 0.34s → **0.16s** | 0.35s → **0.12s** | idle 167 → **104 MB** |
| `claude --help` | 0.12s → **0.04s** | — | peak 98 → **70 MB** |
| `claude -p "hi"` (signed out) | 0.65s → **0.29s** | 0.60s → **0.17s** | peak 229 → **130 MB** |
| Binary size | 428 MB → **295 MB** | | |

Bun's own commit benchmark (`bun build --compile --aot`, Claude Code CLI, scripted session, median of 16): time-to-first-prompt 318 → **141 ms**; peak private memory 185.4 → **44.7 MB**; CPU time 1,542 → **512 ms**; instructions 5,530M → **1,117M**.

## How Bun's AOT works (and why it saves memory)

`bun compile ./app.ts` follows imports, type-checks TypeScript, resolves call targets and object shapes at build time, and emits **ARM64/x64 machine code for every reachable function** (npm packages included) into a copy of the Bun runtime. The runtime is still JavaScriptCore — same JSValue encoding, Structures, GC — **but the JITs are not in the binary**: no parsing, no bytecode, no profiling data, no tiering, no JIT threads compiling and discarding code.

Memory/CPU wins come from (Sumner):
- **32-bit pointers** instead of 64-bit object pointers (pointer compression).
- **Closures/scopes mostly optimized away** (JSC & V8 usually can't, due to lazy-parsing codegen) → fewer allocations, less GC.
- Lower instruction counts than JSC's optimizing JIT tiers for common ops; typed property access = one load from a fixed offset (struct-field style, `ShapeTest` 32-bit compare replaces `CheckStructure`).

Trade-offs vs JIT (from Bun docs): untyped polymorphic code can be *slower* (compiler must prove shapes at build time; `bun compile --explain` lists hot spots); no breakpoints; no cross-compilation (build on the target platform, e.g. in CI/containers); longer builds, nothing cached; replacing built-in methods throws (assigning `Array.prototype.push` → `TypeError`); runtime-generated Wasm/`new Function` code is interpreted. Stay with JIT when hot code is untyped npm JS or WebAssembly-heavy.

## Deployment gotchas (Claude Code-specific)

- AOT binaries **ignore `BUN_INSPECT` and most `BUN_OPTIONS`** — no Bun flags to force JIT.
- Require **stack limit ≥ 540 KB** on Linux/macOS.
- May fail under `vm.overcommit_memory=2` or `ulimit -d` &lt; 7 GB.
- Track issues at `github.com/anthropics/claude-code/issues`; changelog anchor #21339 (official changelog confirms 2.1.339, dated Dec 7 2026, is the first fully-AOT release: "changed the binaries for every platform to be compiled ahead of time").
- Sumner on the stack-limit requirement: "a stack size of 540 KB is industry standard and we don't expect it to cause issues" — file an issue in the Claude Code repo if something breaks.
- Rollout status: AOT binaries are opt-in pre-release (`@anthropic-ai/claude-code@next`); most users still get JIT builds. To compare, build both ways locally: `bun compile --no-aot ./app.ts` (JIT executable) vs `bun compile ./app.ts` (AOT).

## Why it matters

1. **The runtime is now a differentiator you can own.** Anthropic bought the JS runtime and fixed the CLI's economics at the compiler layer — ~3-5x CPU-time cuts on the most-invoked surface of an agent CLI (startup, `-p` one-shots) directly expand what agents can afford to do per token spent.
2. **A counter-example to the Rust migration wave** (GitHub/Copilot, Oct 2026). For I/O-bound agent CLIs, the JIT's warm-up and memory overhead — not JS semantics — were the cost; removing the JIT removed the cost, without a multi-year rewrite.
3. Watch for the stable-Bun gating: AOT is experimental (Nov 2026), so pin expectations for self-hosted CI images until it lands in stable.

## See Also

- `developer-tools-practices/ai-coding-agents/explanation-where-tokens-go-decision-models-harness-optimizations.md` — the other half of agent CLI cost: token-side harness optimizations.
- `developer-tools-practices/ai-coding-agents/explanation-minimax-code-harness-engineering-agent-efficiency.md` — harness engineering for agent efficiency.

## References

- [Anthropic found a way to speed up Claude Code without a Rust rewrite — The New Stack](https://thenewstack.io/claude-code-bun-aot/) (Luke James, 2026-12-10)
- [How Bun's ahead-of-time compiler works — bun.com](https://bun.com/bun-aot-how)
- [Ahead-of-time compilation — Bun Docs](https://bun.com/docs/compiler/aot)
- [oven-sh/bun #45631: bun build --compile --aot](https://github.com/oven-sh/bun/commit/8d5672c5529049f1a9a3453d07e6cd6a1564abc7)
- [Jarred Sumner on X: Claude Code compiled AOT with Bun](https://x.com/jarredsumner/status/2130400680649359760)

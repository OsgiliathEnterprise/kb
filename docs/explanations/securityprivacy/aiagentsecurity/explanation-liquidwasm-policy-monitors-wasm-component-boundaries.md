---
title: 'Type-Correct Is Not Enough: Lessons from Policy Monitors at WebAssembly Component
  Boundaries'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: Type-Correct Is Not Enough: Lessons from Policy Monitors at WebAssembly
  Component (arXiv:2612.13498)'
source_url: https://arxiv.org/abs/2612.13498
date: 2026-12-10
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Type-Correct Is Not Enough: Lessons from Policy Monitors at WebAssembly Component Boundaries

## Overview
Williams (arXiv:2612.13498, submitted 2026-12-08, 37 pages) asks: the Wasm Interface Type (WIT) language lets separately compiled components agree on the *shape* of exchanged values — but how can an interface **owner** enforce rules about which *values* are acceptable while preserving the provider's signature? The paper builds **LiquidWasm**, compiles refinement contracts into Wasm components, and then stress-tests the whole idea against real-world interfaces, finding that type correctness and even formal assurance do not survive contact with caller conventions.

## Technical Approach
- LiquidWasm compiles refinement contracts into WebAssembly components that import and export the *provider's own interface*: each monitor checks arguments, calls the provider **at most once**, preserves provider errors, checks successful results, and reports violations through declared **payload-free error cases**.
- **Lean proofs** cover predicate lowering and an abstract monitor; per-contract certificates plus a structural validator check the generated plan and Rust source.
- Monitors guard Rust and JavaScript providers, compose sequentially, and allow **policy changes without rebuilding providers**.
- Performance on Wasmtime 41: ~**50 ns** added to a 3-byte call, growing ~**0.5 ns per payload byte**.

## The Hard Lessons (why "type-correct is not enough")
- **Real interfaces don't fit the model**: none of 638 published host functions or 3,197 extension functions from 12 applications fit the prototype unchanged. Even after relaxing value-type, resource, and async restrictions, the rejection design admits **none of 373 export-only callbacks** (278 return string/payload-bearing errors; 95 have no result channel).
- **Rejection design is coupled to caller conventions**: in three plugin hosts, returning a policy rejection through an existing string error produced wildly different outcomes — a diagnostic, additional calls, a failed language-server startup, or a *successful listing with missing fields* — depending on the caller.
- Conclusion: assurance tools need **adversarial testing**, because a formally verified monitor can still be silently bypassed or misinterpreted by the caller's error handling.

## Relevance to Our Domain
Highly relevant to agent/plugin sandboxing (skill isolation, MCP-style extension hosts): capability and type boundaries are necessary but insufficient — the *rejection channel* is the attack surface. When designing policy monitors around untrusted plugins, budget for caller-behaviour fuzzing, and prefer payload-free declared error cases over repurposed string errors. The measured per-call overhead (~50 ns) shows enforcement cost is a non-issue at small payloads; interface ergonomics, not performance, is the deployment blocker.

## References
- Paper: https://arxiv.org/abs/2612.13498
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.13498 (citationCount: 0 as of 2026-12-10 — one day after submission)

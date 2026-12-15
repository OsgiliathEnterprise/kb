---
title: 'OpenCode''s Persistent JavaScript REPL: Snapshot-Resumable Interpreters as
  Agent Harness Primitives'
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: TheNewStack
source_url: https://thenewstack.io/opencode-persistent-javascript-repl/
date: 2026-12-15
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# OpenCode's Persistent JavaScript REPL: Snapshot-Resumable Interpreters as Agent Harness Primitives

## Overview

Anomaly (the company behind the open-source coding agent OpenCode) is testing a **persistent JavaScript REPL** that lets AI coding agents write a helper function once and reuse it across all turns of a session, instead of regenerating the same JavaScript helper repeatedly while debugging. The experiment builds on **Psychoscript**, the JavaScript interpreter Anomaly spun out of OpenCode as a standalone MIT-licensed open-source project.

## The Problem: Regenerated Helper Code

An agent working through a stubborn bug often re-emits the same ~500-token helper function several times per session. Every regeneration costs output tokens and adds noise to context. The persistent REPL pattern: define the helper once in the interpreter's state, call it whenever needed — "we've seen it use this to write a helper function once and then continue to use it across turns" (Dax Raad, OpenCode co-creator).

## How It Works

- **Psychoscript** compiles JavaScript to bytecode and executes it inside a virtual machine **with no ambient access**: no file system, network, processes, or timers. It is a confined runtime, not a Node.js embed.
- **Host functions are injected explicitly**: harness developers expose individual host functions to the interpreter, so agents can combine existing tools into new functions strictly within the permissions the developer granted.
- **Snapshot/resume**: improvements to Psychoscript's snapshot capability let OpenCode offer a REPL — execution state can be serialized and restored **in a separate process**. Compare: OpenAI's Codex CLI ships a feature-gated JavaScript REPL that keeps a long-running Node.js kernel alive across tool calls; Psychoscript instead serializes the state itself via its bytecode VM.
- **Enablement**: experimental — developers ask OpenCode to enable the feature.
- This builds on OpenCode 2.0's **Code Mode** (models write JavaScript to orchestrate calls to existing tools); until now, agent-generated orchestration code had a limited lifespan within a single tool call.

## Token Economics (Unproven)

Reusing a 500-token helper saves nearly 500 output tokens per reuse. But the original definition stays in conversation history, and Anomaly has **not published data** on inference cost or task-completion improvements. Context matters: MiniMax ran the same 230 tasks through eight agent harnesses and found its M4 model consumed ~3× more tokens in Claude Code (48.23M) than in pi (17.35M) — harness design is a first-order token-cost variable, independent of the model.

## Fragility: Snapshots Break on Upgrade

Psychoscript's snapshot format ties execution state to a **hash of the interpreter's build**. An incompatible runtime upgrade triggers a `SnapshotError` even if the original JavaScript remains valid. Treat persisted agent-session state as build-versioned data: pin interpreter versions, and plan for snapshot invalidation on upgrades (a concrete instance of the general durable-agent-state compatibility problem).

## When This Pattern Fits

- Building your own agent harness and wanting sandboxed, permission-scoped tool composition (use Psychoscript independently of OpenCode: [github.com/anomalyco/psychoscript](https://github.com/anomalyco/psychoscript)).
- Long agentic debugging sessions with heavy helper-function reuse.
- Where process restarts must not lose in-flight computation state (snapshot/resume beats a persistent kernel process).

## Related Notes

- [MCP Code Mode: Context Engineering for Tool Orchestration](../mcp/explanation-mcp-code-mode-context-engineering.md)
- [MiniMax Harness Token Benchmark](../../aimachinelearning/resourceoptimization/explanation-minimax-harness-token-benchmark.md)

## References

- Original article: [OpenCode wants to stop AI coding agents from rewriting the same code over and over](https://thenewstack.io/opencode-persistent-javascript-repl/)
- Psychoscript repository: [anomalyco/psychoscript](https://github.com/anomalyco/psychoscript)
- Background on Code Mode and OpenCode 2.0: [OpenCode 2.0 shared-service architecture](https://thenewstack.io/opencode-2-shared-service/)

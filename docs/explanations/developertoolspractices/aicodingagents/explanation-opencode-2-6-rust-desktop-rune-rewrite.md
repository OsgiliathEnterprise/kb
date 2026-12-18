---
title: 'OpenCode 2.6.0: Rust/Rune Desktop Rewrite and the 367k-Token Compaction Threshold'
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: TheNewStack
source_url: https://thenewstack.io/opencode-rust-desktop-rewrite/
date: 2026-12-18
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# OpenCode 2.6.0: Rust/Rune Desktop Rewrite and the 367k-Token Compaction Threshold

OpenCode 2.6.0 (Dec 17 2026) makes two distinct architectural moves worth understanding separately: **killing Electron** in the desktop app, and **lowering the context-compaction threshold** based on real spending data.

## 1. Electron → native Rust on Rune

- The SolidJS web client is replaced by a **Rust-based WebAssembly implementation** requiring **JavaScript Promise Integration (JSPI)**, with optional **WebGPU** support.
- Desktop app embeds **Ghostty's terminal engine** plus virtualized code views.
- **Chromium is removed from the startup path**: no browser engine loads unless the integrated browser is enabled, in which case a separate **134–186 MB** component downloads in the background.
- Claimed (vendor, unmeasured in release notes): up to **100× faster**, **~40 MB** CPU-side and **~90 MB** GPU-side memory in Windows Task Manager, installers **~40% smaller**. Treat the 100× figure with caution — the release notes don't say which operations were measured.
- Pattern continuation: the same team's Rust rewrite of the Browse automation tool cut per-connector memory ~**97%**.

**Architectural lesson:** the biggest Electron win here isn't raw speed — it's *lazy-loading the browser engine as an optional 134–186 MB satellite* instead of paying Chromium's startup and memory cost unconditionally.

## 2. Context compaction economics (the data-driven part)

The auto-compaction threshold for Claude sessions dropped from **850,000 → 367,200 tokens**, aligning with Anthropic's reduction of Claude Code's working context to 400k. The rationale comes from a contributor's analysis of **60 days of one heavy user's sessions** (mostly Claude Opus 5.5):

- Only **252 of 3,962 sessions** exceeded 367k tokens — but they accounted for **74% of spending**.
- Earlier compaction cut a 320-step session from **$36.90 → $20.60**, ~**17%** savings over the 60-day window.
- Trade-offs not modeled: long sessions compact ~**2.6× more often**; agents may reread files or recover lost context.
- Escape hatch: override the default with `limit.context`.

**Lesson:** long-context cost is extreme-tail dominated (6% of sessions → 74% of cost). If you operate coding agents, instrument per-session token distributions before tuning compaction.

## 3. Other 2.6.0 harness changes

- Input limit now matches Codex's **500,000 tokens** for GPT-6.1+ and newer Sol/Terra models via direct OpenAI API keys; long-context pricing still triggers above **272,000 tokens**.
- Default **subagent nesting depth raised 1 → 2**: the built-in `general` agent may delegate; `explore` may not. Cost warning: Anthropic's harness audit found mandatory delegation to a specialist subagent raised per-ticket costs ~**55%** in some enterprise deployments.
- **Cross-session tools** enabled by default in local environments; unavailable in workspace sandboxes (isolation boundary preserved).
- Terminal now tracks spending **per immediate child agent** — nested-delegation cost is now visible, though not yet quantified by OpenCode.

## Related notes

- [Claude Code autocompact 400k default](explanation-claude-code-autocompact-400k-default.md) — the upstream policy this threshold aligns with
- Hidden context costs in agent sessions — instrumenting the tail-token sessions that dominate spend

## References

- [The New Stack — OpenCode ditches Electron for Rust](https://thenewstack.io/opencode-rust-desktop-rewrite/)
- [OpenCode desktop README](https://github.com/anomalyco/opencode/blob/dev/packages/desktop/README.md)
- [PR #70567 — Rust desktop rewrite](https://github.com/anomalyco/opencode/pull/70567)
- [PR #69198 — compaction threshold change with usage analysis](https://github.com/anomalyco/opencode/pull/69198)
- [PR #70264 — subagent nesting depth](https://github.com/anomalyco/opencode/pull/70264)

---
title: 'Claude Code Autocompact Default Drops to 400K (v2.1.334): What Changed and
  How to Control It'
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: TheNewStack
source_url: https://thenewstack.io/claude-code-400k-autocompact/
date: 2026-12-05
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# Claude Code Autocompact Default Drops to 400K (v2.1.334): What Changed and How to Control It

Anthropic's **Claude Code v2.1.334** (released the week of 29 November 2026) changes when long sessions get auto-summarized: autocompact now triggers at roughly **400,000 tokens instead of ~967,000** — i.e. the session context is summarized as soon as it hits a cutoff of about **367,000 tokens** rather than 967,000 — on models with a native 1M-token context window.

## What changed, precisely

- **Scope:** all current-generation models with a native 1M context window — per the article, all Fable models, Sonnet 5, Haiku 5.5, and Opus 4.7.
- **Coverage:** interactive sessions *and* scripted runs (`claude -p`) *and* Claude Agent SDK runs.
- **Rollout:** progressive. It was already live for users running Claude Code through third-party providers or with tracking disabled via the Telemetry feature. Affected users see a one-time message: *"Autocompact now defaults to 400k tokens."*

## Why Anthropic moved the threshold

The stated goal is to avoid dragging the full weight of a long coding session into every prompt — reduced token costs and better system memory utilization. Anthropic's own measurement (as reported): raising the autocompact trigger from **320K to 500K raised costs by about 10% while halving the number of compactions** — so compacting at 400K is the "sweet spot" between cost and compaction frequency. The trade-off is that the model sees less raw session history before it's replaced by a summary, which some developers push back on.

## How to inspect and control it

| Task | Command / setting |
| --- | --- |
| See your current default | run `/autocompact` by itself in the CLI |
| Find it in settings | `/config` (CLI) or the Config tab in the desktop app — new row: **"Auto-compact window"** |
| Roll back to the 1M cutoff | `/autocompact 1m` |
| Same, via environment (cloud/CI) | `CLAUDE_CODE_AUTO_COMPACT_WINDOW=1000000` |
| Targeted compaction with instructions | `/compact focus on the auth migration` — retain specific context across the summary |

## Key takeaways

- If your long Claude Code sessions suddenly compact earlier, it's v2.1.334: the default trigger moved from ~967K to ~367–400K tokens for 1M-context models.
- The knob is `Auto-compact window` in `/config`; rollback is `/autocompact 1m` or `CLAUDE_CODE_AUTO_COMPACT_WINDOW=1000000`.
- Use `/compact <instruction>` to steer what the summary retains — that's the practical mitigation for "the model forgot something after compaction".
- For scripted/SDK pipelines, expect earlier compactions now and budget context accordingly; the environment variable is the CI-friendly control.

## Related notes

- [AWS Strands Stash: context as files in a workspace](../localaiagents/explanation-aws-strands-stash-context-filesystem.md)
- [Don't over-engineer it: minimal-change prompting for coding agents](explanation-dont-over-engineer-it-minimal-change-prompt.md)

## References

- [Claude Code will now summarize your session at 400K tokens instead of 1M (The New Stack, source article)](https://thenewstack.io/claude-code-400k-autocompact/)

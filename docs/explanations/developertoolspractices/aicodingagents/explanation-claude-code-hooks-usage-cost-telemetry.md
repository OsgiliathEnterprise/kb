---
title: Claude Code Hooks for Metadata-Only Usage and Cost Telemetry
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: DZone AI/ML
source_url: https://dzone.com/articles/claude-code-usage-tracking
date: '2026-12-30'
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# Claude Code Hooks for Metadata-Only Usage and Cost Telemetry

Claude Code hooks can capture session usage, tool activity, and cost without inspecting prompts or responses. The article describes a third-party telemetry setup configured through `settings.json`, with small shell scripts in `~/.claude/hooks`.

![Claude Code hooks cost ledger](claude-code-hooks-cost-ledger.svg)

## Design rules

1. **Never derive cost from tokens.** Carry and label the value reported by Claude Code, especially `cost.total_cost_usd`; do not estimate a dollar amount from token counts.
2. **Send structure, not content.** Record counts, names, and timings. Prompts, responses, tool arguments, and file contents remain on the machine.
3. **Never break a session.** A telemetry hook failure exits quietly so it cannot block engineering work.
4. **Expose gaps.** Label missing or delayed cost values instead of treating them as zero.

## Hook flow and cost sources

- `sync-context` on `SessionStart` registers the other hooks idempotently and removes duplicates.
- The status line or VS Code/Desktop plugin writes a cost snapshot each turn.
- `post-tool` on `PostToolUse` increments tool counts and sends periodic snapshots.
- `push` on `Stop` sends a session snapshot after each response.
- `session-insights` on `Stop` and `SessionEnd` builds the session record and final cost.
- `cost-ledger` preserves cost state across restarts and resumes.

Terminal sessions can read the running total from the status line. VS Code and Desktop need a plugin because they do not run the same status line. At exit, the engine writes a `cost-state` record into the transcript, providing the most complete figure because it includes the final turn that `Stop` does not see.

The resulting event stream feeds ingestion, storage, and dashboards. Operational risks include delayed final costs, missing records after abrupt exit, version changes during a session, and older SDK versions that do not expose cost data.

## References

- [Original article: How to Measure AI-Assisted Engineering Without Reading a Single Prompt](https://dzone.com/articles/claude-code-usage-tracking)
- [RSS feed item used for discovery](https://feeds.dzone.com/link/23558/17578896/claude-code-usage-tracking)

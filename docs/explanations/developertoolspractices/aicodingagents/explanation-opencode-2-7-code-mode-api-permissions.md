---
title: OpenCode 2.7 Code Mode API Permissions
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: TheNewStack
source_url: https://thenewstack.io/opencode-code-mode-api/
date: '2026-12-29'
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# OpenCode 2.7 Code Mode API Permissions

OpenCode 2.7.0 introduces a separate `opencode_api` permission for Code Mode scripts that call the agent's internal API through `fetch("opencode://...")`. Blocking shell access is no longer sufficient to block those calls. The change also graduates subagent/background-job coordination and preserves active work across context compaction.

![OpenCode Code Mode permission flow](opencode-2-7-code-mode-api-permissions.svg)

## Permission model

Before this change, an internal API fetch was checked as a shell action. PR #76081 switches it to the `opencode_api` action with pathname-only resources such as `GET /api/session`; query parameters do not become part of the resource rule. Existing `shell: deny` and `webfetch: deny` rules therefore no longer block internal API calls, while a blanket `*: deny` still does.

Teams restricting agents must review `opencode_api` rules explicitly. Method-and-path rules provide coarse endpoint control, not fine-grained query or argument control.

PR #75959 also enforces a curated runtime allowlist at the internal router. Its description lists 84 active routes, including job inspection/cancellation and MCP resource/connect/disconnect operations, while denying unlisted routes with HTTP 403. This restriction applies to the internal Code Mode path; the external HTTP API is unchanged. The 84-route figure belongs to the PR's described merge state; the v2.7.0 tag may contain later route additions, so check the `allowed` list in your installed release before treating the count as invariant.

The built-in Plan agent denies `opencode_api` by default through PR #77072, preventing planning mode from mutating sessions, switching agents, or creating worktrees through Code Mode. Users and plugins can override that default through agent permissions.

## Related behavior changes

- The standalone `webfetch` tool is retired in favor of Code Mode `fetch()`. External web requests remain governed by the existing `webfetch` permission; internal `opencode://` requests use `opencode_api`.
- PR #75744 makes `subagent_join` the default. Subagents wait for launched background jobs before reporting completion, avoiding a “change finished” report while tests are still running.
- Long-running processes can use `persistent: true` to remain alive after the subagent finishes.
- Compaction checkpoints retain records of active subagents and running background jobs when earlier context is summarized.

The security lesson is to treat permission actions as a policy migration: upgrading OpenCode without reviewing the new action can silently remove the protection previously supplied by shell restrictions.

## References

- [The New Stack article on OpenCode 2.7](https://thenewstack.io/opencode-code-mode-api/)
- [OpenCode v2.7.0 release tag](https://github.com/anomalyco/opencode/releases/tag/v2.7.0)
- [PR #76081: gate `opencode://` fetch with `opencode_api`](https://github.com/anomalyco/opencode/pull/76081)
- [PR #75959: enforce the internal API allowlist](https://github.com/anomalyco/opencode/pull/75959)
- [PR #75744: default subagent joining](https://github.com/anomalyco/opencode/pull/75744)
- [PR #77072: deny API access on the Plan agent](https://github.com/anomalyco/opencode/pull/77072)
- [`allowed` list in the v2.7.0 tag](https://github.com/anomalyco/opencode/blob/v2.7.0/packages/core/src/codemode/api.ts)

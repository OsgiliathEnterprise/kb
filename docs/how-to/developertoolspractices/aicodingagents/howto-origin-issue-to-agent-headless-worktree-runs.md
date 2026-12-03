---
title: How to Hand a Tracker Issue to a Headless Coding Agent on Your Own Machine
  (Origin)
diataxis: How-to Guide
domain: developer-tools-practices
topic: ai-coding-agents
source: DZone AI/ML
source_url: https://dzone.com/articles/origin-ai-agent-workflows
date: 2026-12-03
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- how-to
---
# How to Hand a Tracker Issue to a Headless Coding Agent on Your Own Machine (Origin)

**Goal:** turn a tracker issue into an autonomous agent run that executes *on your machine* in an isolated git worktree, records who/what/how-much it cost on the issue itself, and ends at an open PR — never a merge. This walkthrough is based on [Origin](https://getorigin.io/)'s published workflow (Troian Serhii, DZone Dec 2026).

## Prerequisites

1. The **Origin CLI** installed on your machine.
2. At least one agent CLI signed in: Claude Code, Codex, Gemini CLI, Cursor, Copilot CLI, or Antigravity.
3. (For the UI button) run `origin url-handler install` once so the Start button's `getorigin://` link can reach your machine. The link carries only repo + issue IDs; the CLI reads the issue with *your* key and starts *your* agent. Origin's server never runs code.

## Step 1 — Get the issue into one list

Origin aggregates five sources into a single prioritized list: GitHub and GitLab issues (two-way sync), Jira, issues created in Origin, security alerts from Dependabot/code scanning, and TODOs that agents left in the repo's memory notes. The host stays owner of title/body/labels/assignees/open-closed; Origin owns the states the host lacks: *in progress*, *in review*, *blocked*.

## Step 2 — Start the run

```shell
# foreground: opens a terminal in your checkout with agent + prompt
origin issue start OR-44 --agent claude

# background: headless, isolated worktree on branch issue/OR-44-...
origin issue start OR-44 --agent claude --background
```

The prompt is built from the issue plus the repo's memory notes (e.g. 4,418 chars / 10 lines) and is editable before launch. In background mode there is no terminal: when the agent exits cleanly, Origin pushes the branch and opens a PR. It **never merges and never force-pushes**. Your own checkout can stay dirty because the run happens in a fresh worktree.

## Step 3 — Pre-flight checks (automatic for background runs)

1. **Signed-in check.** A signed-out Claude Code used to exit in a second with "Not logged in" while the run still looked completed. Now nothing starts, no worktree is made, and the issue shows a failed run with the reason.
2. **Task-clarity check.** A background agent has nobody to ask, so before starting, Claude or Codex reads the repo in read-only mode (no hooks, no session saved) and answers one question: *is this clear enough to do?*
   - Yes → it writes a short brief (files + approach) into the prompt.
   - No → it asks up to three questions, which appear on the issue; nothing starts until you answer via UI or:

```shell
origin issue answer OR-44 "Keep v1 readable; consumers must handle both"
```

Runs can also stop and ask mid-flight. Answering resumes the *same* agent session if it's on this machine (`claude --resume`, `codex exec resume`), so the agent keeps what it already read; otherwise a fresh start carries every answer in the prompt.

## Step 4 — Read the run table

Every attempt stays on the issue: who ran it, which agent and model, duration, **AI cost**, lines changed, and whether the PR was merged. Each row links to the captured session (every prompt, tool call, diff). Status follows the work automatically: start/claim → *in progress*, PR open → *in review*, PR merged → closed, PR closed unmerged → back to *in progress*. An agent can also end with a line like `[Origin: Outcome] blocked — which schema version?` and the issue goes to *blocked* with that question attached. Full logs stay local in `~/.origin/agent-runs/`; the server receives only status, exit code, and the last few lines.

## Step 5 (optional) — Race multiple agents

```shell
origin issue race OR-44 --agents claude,codex
origin issue runs          # what is running right now
```

Each agent runs in the background on its own branch from the same base; each clean finish opens its own PR. Merge the best one. A real example from the post: a Dependabot alert for `source-map-js` — Claude's PR merged at **$0.50**, Codex's was closed after costing **$0.96** on ~10× the tokens. Over dozens of issues this table tells you which agent to give which kind of work; `origin benchmark replay-tasks` replays a closed issue on other agents and grades them against the tests the merged PR added.

## Step 6 (optional) — Let agents pull from a queue

Origin's MCP server exposes `list_tasks`, `take_task`, `finish_task`, `release_task`. A claim is a single conditional database write, so two concurrent agents can never take the same issue; claims are **30-minute leases** renewed by heartbeat — if an agent dies the lease expires and the task is free again with no cleanup job. Issues with open dependencies are not served.

## Guardrails (what it will not do)

- No code runs on Origin's servers — your CLI, your account, your machine.
- No blanket permission bypass: each agent gets its narrowest unattended mode (Claude `--permission-mode auto`, Codex `workspace-write` sandbox, Antigravity per-run project limited to git + read-only with no network, scoped `.cursor/cli.json`).
- Never merges, never force-pushes — it opens a PR and stops.
- Background runs stop after **120 minutes** by default, killing every process the agent started.

## References

- [Hand an Issue to an Agent and Let It Run on Your Machine — DZone (Troian Serhii, Dec 2026)](https://dzone.com/articles/origin-ai-agent-workflows)
- [Original post: getorigin.io/blog/hand-an-issue-to-an-agent](https://getorigin.io/blog/hand-an-issue-to-an-agent)

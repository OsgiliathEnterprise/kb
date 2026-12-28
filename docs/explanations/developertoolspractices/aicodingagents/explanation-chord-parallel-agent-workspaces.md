---
title: 'Chord: Parallel Coding-Agent Workspaces with Git Worktrees and Lane Isolation'
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: HackerNews
source_url: https://chord.xerus.ai
date: 2026-12-28
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# Chord: Parallel Coding-Agent Workspaces with Git Worktrees and Lane Isolation

The HackerNews item points to Chord, a desktop workspace for running coding agents in parallel. The official Chord documentation was fetched on 2026-12-28 to verify the architecture details. Chord is not itself a coding agent: it coordinates existing agent CLIs, Git branches, worktrees, documents, tickets, and pull requests. It supports macOS on Apple silicon, Windows x64, and Linux x64.

## Work item and lane model

A **work item** ties one piece of work to a Git branch, agent sessions, shared documents, linked tickets, and a pull request. A **lane** is one agent session working in its own Git worktree on its own branch. This isolates parallel edits: agents in different lanes do not overwrite the same files. When the branches are merged, humans still review the changes and resolve conflicts.

The docs describe two different rollback semantics that should not be conflated:

- **Reset to here** is available for Claude Code and Codex. It restores files and rewinds the agent conversation.
- **Reset files to here** restores files but leaves the agent's conversation memory intact. Chord offers this for agents whose conversation it cannot rewind.

Before a reset, Chord saves the current files as a checkpoint. Commits made since the selected turn remain on the branch.

## Run scripts and per-lane environments

Repository settings can define setup, run, test, and teardown scripts. A team can save them to `.chord.json` in the main checkout and commit that file. The documented example uses `runMode: "perWorktree"`; `solo` runs one lane at a time in the repository's own folder, which can help with fixed ports or Docker Compose.

Per-lane processes receive `CHORD_PORT`, `CHORD_LANE_ID`, `CHORD_ROOT_PATH`, `CHORD_SOURCE_PATH`, and `CHORD_DEFAULT_BRANCH`. In per-worktree mode, each lane gets a block of ports and uses `CHORD_PORT` as the first port. Git ignores files are not present in a new worktree, so Chord copies `.env*` and `.envrc` from the main checkout into each new lane by default; the copied-file list is configurable. Teams should review this behavior before sharing workspaces because environment files can contain secrets.

```json
{
  "scripts": {
    "setup": "npm install",
    "run": { "web": "npm run dev", "worker": "npm run worker" },
    "test": "npm test"
  },
  "runMode": "perWorktree"
}
```

## Agent, MCP, and credential boundaries

Chord supports more than twenty coding-agent CLIs. Six run as native chat inside Chord: Codex, Claude Code, Qwen Code, OpenCode, GitHub Copilot, and Goose. Other agents run in the built-in terminal. MCP servers can be added once and written into each selected agent's own configuration. Each agent still signs in with the user's own account or API key, and the agent provider bills that account directly.

The docs divide data into three boundaries:

- **Stays on the machine:** repositories, worktrees, files, agent runtimes, session history, and credentials in operating-system secure storage.
- **Syncs to Chord:** work items, conversations, documents, comments, versions, and—for shared work—Git state, lanes, and sessions.
- **Goes to chosen providers:** prompts and files sent to the selected agent provider; Team Pulse summaries through the user's OpenRouter key; connected GitHub, Linear, Jira, or Confluence integrations.

Anonymous usage data through PostHog can be disabled in settings.

![Chord work item with isolated agent lanes](explanation-chord-parallel-agent-workspaces.svg)

## Related notes

- [Codex multi-repo sessions: `--add-dir` versus a Git worktree per repo](explanation-codex-multi-repo-add-dir-vs-worktrees.md)
- [Run an agent from an issue to a headless worktree run](../../../how-to/developertoolspractices/aicodingagents/howto-origin-issue-to-agent-headless-worktree-runs.md)

## References

- [Original Show HN link: Chord multiplayer workspace for coding agents](https://chord.xerus.ai)
- [Chord official documentation](https://chord.xerus.ai/docs)
- [Chord product page](https://chord.xerus.ai/)

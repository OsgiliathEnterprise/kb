---
title: 'Antigravity CLI Session Control: /fork vs /rewind vs /compact, Health Check,
  and Swarm Fork'
diataxis: How-to Guide
domain: developer-tools-practices
topic: ai-coding-agents
source: DEV.to
source_url: https://dev.to/hippo0913/google-antigravity-agy-faq-agy-install-fork-chat-browser-extensions-troubleshooting-5b3d
date: 2026-12-09
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- how-to
---
# Antigravity CLI Session Control: /fork vs /rewind vs /compact

Long `agy` sessions hit three distinct problems that people solve with the wrong command: you want to **try Plan B** without polluting a 20-turn context (`/fork`), the **last turns went wrong** and you want to roll back (`/rewind`), or the direction is right but the **context window is nearly full** (`/compact`). This note is the verified decision procedure, cross-checked against the official Antigravity CLI docs, complementing the migration note [[howto-migrate-gemini-cli-to-antigravity-cli]].

## Four entry points, one agent

The same agent, Rules, Skills, Hooks, and MCP config run across four surfaces — pick the one matching your workflow:

| Entry point | Role | Best fit |
|---|---|---|
| `agy` CLI | Terminal TUI + headless `-p` scripting | tmux dwellers, CI/shell scripting |
| Antigravity 2.0 Desktop | Side-by-side sessions, Scheduled Tasks, Remote Control | supervising multiple agents |
| Antigravity IDE | VS Code-based editor, Tab completions, `Cmd+I` inline edits | editor-first work |
| Python SDK (`google-antigravity`) | async programmatic interface | backend services, eval pipelines, orchestrators |

## 30-second install health check

```bash
agy install          # wire up env vars + shell integration
agy --help           # version, flags, subcommands
agy models           # auth + available models
agy usage            # quota
agy mcp list         # installed MCP servers
agy plugin list      # plugin status
agy conversations list   # inspect/clean local session history
```

Only two config locations matter:

- **Global:** `~/.gemini/antigravity-cli/settings.json` (CLI defaults, model, approval mode) and `~/.gemini/config/` (cross-project `AGENTS.md`, Skills, MCP, Plugins; per-project files under `~/.gemini/config/projects/<id>.json`).
- **Project-level:** `<repo-root>/.agents/` — repo-scoped Rules/Skills/Hooks, committable to Git for the team.

Useful startup flags: `agy --mode plan --effort high --sandbox`, `agy -c` (continue most recent in this directory), `agy -r <conversation-id>`.

## Choosing the right session-control command

| Command | Alias | Mutates original? | Use when |
|---|---|---|---|
| `/fork [project_id]` | `/branch` | **No** — new branch session | Comparing two refactor/architecture options from warm context; fork into another configured project |
| `/rewind` | `/undo` | Yes — rolls back timeline | Agent misunderstood requirements; bad diffs — jump back before divergence. **In the CLI this also reverts file changes** made after the point |
| `/compact [focus]` | — | Yes — folds earlier turns into a checkpoint | `/context` near token ceiling; summarize while pinning constraints; continue with `agy -c` |
| `/resume <id>` | `/switch`, `/conversation` | No — switches sessions | Move between main thread and `/fork` branches (accepts unique ID prefixes) |
| `/btw <question>` | — | No — read-only fork | Quick side question without touching the main conversation |

Decision tree: long session hits a fork in the road → *is the current direction right?* **No** → `/rewind` to before divergence. **Yes, but options branch** → `/fork` to test Plan B, `/resume` back to main if A wins. **Yes, but context is nearly full** → `/compact` with key constraints.

## Gotchas that bite in practice

1. **`/fork` clones conversation state, not your Git working tree.** If the session already edited files, pair forks with `git stash` / `git worktree`, or give concurrent `/swarm` workers `workspace:"branch"` copies.
2. **CLI `/rewind` reverts files too.** Commit or copy edits you want to keep *before* rewinding. For conversation-only rollback: transcript mode (Esc twice on an empty prompt, `v1.5.19+`), pick a prompt with `[`/`]`, press `r` twice — files untouched.
3. **`/fork` is TUI-only:** not available in headless mode (`-p`/`--print`), not in remote conversations, and executable-custom-agent conversations can't be forked from the App.
4. **Cross-project fork:** `/fork <project_id>` loads `~/.gemini/config/projects/<project_id>.json` and attaches the branch to that project; an unknown ID errors out and keeps you in the current conversation.
5. **Sessions are cwd-scoped:** `agy` only lists/resumes conversations tied to your current directory — context hygiene by design.
6. **`agy conversations compact` ≠ `/compact`:** the former is an offline DB maintenance op (dedupe metadata, reclaim pages, `--dry-run`, `--undo <id>`, originals kept as backups); `/compact` summarizes live prompt context.

## Giving a swarm worker warm context

In `/swarm`, new workers start **cold** — none of the coordinator's research. Add a worker from an existing member's context:

```
/swarm add fork:"coordinator" @refactor-impl
```

The worker inherits that member's full message history and file-read state — saving tokens and redundant repo reads. (Workers share your workspace by default; the coordinator can hand each its own working copy when edits collide. Waiting workers sleep on the board and cost no tokens.)

## References

- **DEV.to — Google Antigravity (AGY) FAQ (original article):** [https://dev.to/hippo0913/google-antigravity-agy-faq-agy-install-fork-chat-browser-extensions-troubleshooting-5b3d](https://dev.to/hippo0913/google-antigravity-agy-faq-agy-install-fork-chat-browser-extensions-troubleshooting-5b3d)
- **Official docs — Managing conversations (fork/rewind/compact):** [https://antigravity.google/docs/cli/conversations/](https://antigravity.google/docs/cli/conversations/)
- **Official docs — Fork conversations:** [https://antigravity.google/docs/fork/](https://antigravity.google/docs/fork/)
- **Official docs — Swarm (/swarm):** [https://antigravity.google/docs/swarm/](https://antigravity.google/docs/swarm/)
- **Official docs — CLI command reference:** [https://antigravity.google/docs/cli/reference/](https://antigravity.google/docs/cli/reference/)

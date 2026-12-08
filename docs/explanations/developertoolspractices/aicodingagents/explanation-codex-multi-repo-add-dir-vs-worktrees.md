---
title: 'Multi-Repo Agent Sessions: Codex --add-dir vs a Git Worktree Per Repo'
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: DEV.to Tech News
source_url: https://dev.to/mnzs/codex-across-multiple-repos-add-dir-vs-a-worktree-per-repo-3593
date: 2026-12-08
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# Multi-Repo Agent Sessions: Codex `--add-dir` vs a Git Worktree Per Repo

**Scenario:** one feature spans three repos — an API, a web app, and a shared `types` package. In Codex CLI the usual way to reach all three from one session is repeating `--add-dir`. That grants write access, but it does **not** put the repos on one branch: each stays on whatever is checked out, and branch creation, tracking, and cleanup are on you.

## What Codex Offers on Its Own (and the Gaps)

| Feature | What it does | Gap |
|---|---|---|
| `--add-dir <DIR>` (repeatable) | Adds an extra **writable root**, used as-is | Creates nothing; every added dir is writable (no read-only option); scope changes mid-session need a restart with one more flag |
| `--worktree` | Runs the session in a new **managed** Git worktree under `$CODEX_HOME/worktrees`, starting from the chosen branch's HEAD in detached HEAD | One worktree, in **one** repo |
| `AGENTS.md` discovery | Global file in Codex home, then each file on the path from the project root (usually Git root) down to the cwd | Undocumented whether `AGENTS.md` in `--add-dir` directories loads — third-party guides disagree; don't rely on either way |

## The Manual Multi-Repo Worktree Pattern

Create a worktree in each repo **on one shared branch name**, then start one Codex session over all of them:

```bash
git -C api   worktree add -b billing-currency ../api-billing-currency
git -C web   worktree add -b billing-currency ../web-billing-currency
git -C types worktree add -b billing-currency ../types-billing-currency

cd api-billing-currency
codex --add-dir ../web-billing-currency --add-dir ../types-billing-currency
```

Hard parts a one-off doesn't prepare you for:

1. **No read-only set.** If `types` should only be *read* for this feature, nothing in the command says so — `--add-dir` exists precisely to grant writes.
2. **Scope changes are manual.** Discovering halfway through that `types` needs the change means creating its worktree and restarting Codex.
3. **Cleanup and delivery are per repo.** Each repo needs its own `git worktree remove`, branch delete, push, and PR. Re-running the commands while the branch exists fails: `fatal: a branch named 'billing-currency' already exists`.

## The Harness Pattern: View Dir + Guard Hook

Agent-harness tools around this problem (the article demos `ivar` 0.23.1, which added Codex as a session provider in 0.22.0) converge on a reusable pattern worth understanding independent of the specific tool:

- **A registry/manifest of repos** ("hall": a git repo with a manifest) that **promotes** a repo onto a feature: creates the branch off that repo's default branch plus a git worktree for it. Only repos the feature actually changes get promoted; the rest stay read-only on their default branch.
- **A view dir:** a directory of symlinks (one per repo, pointing at the correct worktree) with a generated `AGENTS.md`/`CLAUDE.md`. All repos sit under one directory, so no `--add-dir` flags are needed, and because the view dir lives inside the harness repo, the harness root is the Git root — so instruction-file discovery works predictably. Per-repo instruction files are injected lazily as extra context when the agent first touches that repo.
- **A PreToolUse guard hook** denies writes outside the promoted (writable) set. A denial names the offending file, the writable set, and the fix (`promote <repo>` to make it writable) — the model can recover in-conversation instead of flailing.

### The Trust Model (Codex-Specific, Generic Lesson)

Codex refuses to load a project's config/hooks until trusted, and the harness refuses to start an *unguarded* session:

1. **Folder trust** — recorded as `trust_level = "trusted"` for the path in `$CODEX_HOME/config.toml`. Without it, none of the project's `.codex/` config loads: no guard, no MCP servers.
2. **Hook trust** — Codex stores a SHA-256 hash of each trusted hook; if the hook changes (e.g. after a harness upgrade), trust lapses and it asks again. `ivar session start` blocks with "the guard hook has never been trusted" rather than starting unguarded.

Caveat: `IVAR_CODEX_BYPASS_HOOK_TRUST=1` launches Codex with `--dangerously-bypass-hook-trust`, skipping review for **every** project hook — yours, the harness's, and any arriving with a cloned/pulled repo. Broad switch; only for halls whose repos you trust. (It does not skip folder trust.)

### Provider Config Map (Same Feature, Different Harnesses)

| Concern | Codex | Claude Code |
|---|---|---|
| Instructions in view dir | `AGENTS.md` | `CLAUDE.md` |
| Guard/memory hooks | `.codex/hooks.json` | `.claude/settings.json` |
| MCP servers | `[mcp_servers.<hall>-<name>]` in `.codex/config.toml` | `.mcp.json` |
| Skills | `.agents/skills/` | `.claude/skills/` |

The feature itself doesn't depend on which provider opens it — only *where each harness reads its configuration* differs. Delivery: preview, approve, then one push + one PR per promoted repo.

## When to Use Which

- **One-off, 2 repos, same branch not required:** plain `codex --add-dir ../other` is fine.
- **One feature across N repos, needs atomic branch naming, reviewable read-only set, and scripted delivery:** per-repo worktrees + one session over a view dir; enforce the writable set with a hook, since the CLI flags cannot express read-only.

## References

- **DEV.to — Codex across multiple repos: --add-dir vs a worktree per repo (source article)**: [https://dev.to/mnzs/codex-across-multiple-repos-add-dir-vs-a-worktree-per-repo-3593](https://dev.to/mnzs/codex-across-multiple-repos-add-dir-vs-a-worktree-per-repo-3593)
- **Codex CLI reference (--add-dir, --worktree)**: [https://developers.openai.com/codex/cli/reference](https://developers.openai.com/codex/cli/reference)
- **Codex AGENTS.md guide**: [https://developers.openai.com/codex/guides/agents-md](https://developers.openai.com/codex/guides/agents-md)
- Related notes: [[explanation-compose-orchestrating-coding-agents-multi-repo-migrations]], [[howto-origin-issue-to-agent-headless-worktree-runs]], [[explanation-markdown-is-not-a-firewall]]

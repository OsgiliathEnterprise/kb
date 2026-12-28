---
title: How to Prevent Claude Code Project Path Collisions
diataxis: How-to Guide
domain: developer-tools-practices
topic: ai-coding-agents
source: DEV.to Tech News
source_url: https://dev.to/joshinamsterdamai/claude-code-gave-one-projects-memory-to-another-the-folders-were-shop-api-and-shopapi-11d4
date: 2026-12-28
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- how-to
---
# How to Prevent Claude Code Project Path Collisions

A DEV.to report describes `shop-api`, `shop_api`, and `shop.api` producing the same Claude Code project directory and therefore sharing session or auto-memory state. The underlying issue is the derived storage name, not the folder's visual appearance.

## What the official documentation says

Claude Code stores transcripts as JSONL at `~/.claude/projects/PROJECT/SESSION_ID.jsonl` by default. The `PROJECT` name is derived from the whole working-directory path by replacing non-alphanumeric characters with `-`. Long converted names are truncated to 200 characters and given a hash of the full path. Auto memory normally lives beside the transcripts in `PROJECT/memory/`.

This means punctuation and several non-ASCII characters can collapse distinct paths onto one derived name. The article's examples are a useful warning, but the official rule is the authoritative description.

## Procedure

1. Check the installed Claude Code version with `claude --version`.
2. Before relying on project memory, inspect the derived directory under `~/.claude/projects/` or the directory selected by `CLAUDE_CONFIG_DIR`.
3. For hosts or embedded environments that need an explicit, stable project name, set both variables in the shell that starts Claude Code:

```bash
export CLAUDE_CONFIG_DIR="$HOME/.claude-shop-api"
export CLAUDE_CODE_PROJECT_DIR_NAME="shop_api"
claude
```

   `CLAUDE_CODE_PROJECT_DIR_NAME` requires Claude Code v2.1.234 or later, accepts 1–64 letters, digits, hyphens, or underscores, and is ignored when `CLAUDE_CONFIG_DIR` is unset. It is read once at startup, so a settings-file `env` block is not sufficient. Using the same explicit name for different repositories can itself merge state; choose names deliberately.
4. Verify transcripts and auto memory under `$CLAUDE_CONFIG_DIR/projects/CHOSEN_NAME/`; resume a known session with `claude --resume SESSION_ID`.

## Do not confuse memory and transcript overrides

The article also mentions an `autoMemoryDirectory` setting. Current documentation allows a custom absolute path or a path beginning with `~/`, for example `"autoMemoryDirectory": "~/my-custom-memory-dir"` in project settings. That changes the auto-memory location; it does not provide the same explicit transcript-directory control as `CLAUDE_CODE_PROJECT_DIR_NAME`. Project settings also inherit workspace-trust and read-boundary rules.

[Excalidraw diagram: derived project names and explicit overrides](howto-claude-code-project-path-collisions.svg)

## Related notes

- [Claude Code task-list persistence](howto-claude-code-task-list-persistence.md)

## References

- [Claude Code gave one project's memory to another (DEV.to, original article)](https://dev.to/joshinamsterdamai/claude-code-gave-one-projects-memory-to-another-the-folders-were-shop-api-and-shopapi-11d4)
- [Claude Code sessions: where transcripts are stored](https://code.claude.com/docs/en/sessions#where-transcripts-are-stored)
- [Claude Code memory and autoMemoryDirectory](https://code.claude.com/docs/en/memory)

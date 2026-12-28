---
title: Keep Claude Code Task Lists Visible Across Sessions
diataxis: How-to Guide
domain: developer-tools-practices
topic: ai-coding-agents
source: DEV.to Tech News
source_url: https://dev.to/bbt_c84feb0f535/why-does-claude-code-forget-its-task-list-between-sessions-and-what-makes-a-list-like-osfoundry-4if1
date: 2026-12-28
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- how-to
---
# Claude Code task-list persistence

The source distinguishes a session worker's scratchpad from a durable record of work owed to someone else. Claude Code task files are written under `~/.claude/tasks/<list-id>/`, one JSON file per task. Unless `CLAUDE_CODE_TASK_LIST_ID` is set, the list ID is the session ID, so a new session looks in a different folder even though the old files remain on disk.

## Share a scratchpad across sessions

Use the same named list:

```bash
CLAUDE_CODE_TASK_LIST_ID=school-site claude
```

A second session using `school-site` sees the same tasks. A different machine or a wiped home directory does not: the scratchpad is local to one home directory and is not a durable shared record.

The source also reports that task tools may be disabled on newer models. If needed, it documents:

```bash
CLAUDE_CODE_ENABLE_TODO_TOOLS=1
```

The cited sources differ on the exact version boundary (v2.1.233 versus v2.1.268), so verify behavior on the installed Claude Code version rather than relying on a single version number.

## Move open work to a durable record

For work another person is waiting on, use a workspace-backed record with status, priority, due date, tags, notes, and subtasks. The source's osFoundry MCP integration offers `propose_gitnest_work`, which prepares a work item for human approval rather than letting the agent directly mark something owed.

Its proposal schema requires `repository_id`, `title`, and an `idempotency_key` of 8–128 characters, and rejects unknown fields. A hash of repository and title can make retries idempotent, but renaming a task changes the hash; a stable issue or task identifier is safer. The article's script modeled file layout and schemas without running Claude Code or calling the real service, so those limitations matter.

## Audit recurring-task coverage at handoff

A related DEV.to article describes a 50-line Python script that compares two CSV files before using Claude and osFoundry to fill handoff gaps:

1. Create `tasks.csv` with one row per recurring task: name, frequency, next due date, and expected minutes.
2. Create `articles.csv` with one row per knowledge-base page: title, publication status, and a `covers` column containing task IDs.
3. Count a task as covered only when a **published** article references its ID. The source reports that the connector's `search_knowledge_base` searches current published articles; verify that behavior against the installed connector version.
4. Report both coverage rates:
   - uncovered tasks divided by total tasks;
   - uncovered annual runs divided by total annual runs, counting a weekly task as 52 runs and an annual task as one. This exposes annual tasks hidden by frequency-weighted percentages.
5. Sort gaps by next due date. Do not infer coverage from shared title keywords; ask the agent to quote the covering sentence and cite the article row, then have a human validate the mapping.

The source's 24-task example is explicitly invented: 13/24 tasks are uncovered (54%), but 92/456 annual runs are uncovered (20%). Treat those figures as a worked example, not a benchmark. A published page proves existence, not usefulness, and an incomplete input task inventory produces false assurance.

The official osFoundry Knowledge Base page confirms versioned articles and hybrid semantic/keyword retrieval with source citations; it does not independently verify the published-only connector behavior described by the article.

## References

- [Original analysis and experiment](https://dev.to/bbt_c84feb0f535/why-does-claude-code-forget-its-task-list-between-sessions-and-what-makes-a-list-like-osfoundry-4if1)
- [Related handoff-coverage audit and CSV method](https://dev.to/bbt-it/come-trovare-le-attivita-ricorrenti-che-mancano-nel-passaggio-di-consegne-prima-che-claude-e-2oge)
- [Official task-list documentation](https://code.claude.com/docs/en/interactive-mode#task-list)
- [Reported session/task-list issue](https://github.com/anthropics/claude-code/issues/90731)
- [osFoundry Knowledge Base overview](https://osfoundry.io/it/platform/kb-properties)

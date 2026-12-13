---
title: 'One Entry Point for AI Instructions: Keeping the Same Premises Across Multiple
  AI Tools and Accounts'
diataxis: How-to Guide
domain: developer-tools-practices
topic: ai-coding-agents
source: DEV.to Tech News
source_url: https://dev.to/aws-builders/one-entry-point-for-ai-instructions-keeping-the-same-premises-across-multiple-ai-tools-and-accounts-19ne
date: 2026-12-04
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- how-to
---
# One Entry Point for AI Instructions: Keeping the Same Premises Across Multiple AI Tools and Accounts

**Goal:** Stop re-explaining who you are, what you do, and how you want answers every time you start a conversation or switch AI tools. Keep all premises in **one instruction file in a Git repository**, and make every tool/account point to it with a few pointer lines — so the AI starts from identical premises everywhere, and fixing one premise fixes it everywhere.

![Single entry point for AI instructions](howto-single-entry-point-ai-instruction-files.svg)

## Why per-conversation or per-tool settings fail

1. **Inconsistency:** on busy days you explain less; the answer quality drifts even for identical requests, and every new conversation/tool requires re-explaining from scratch.
2. **Staleness:** a saved paragraph you paste in goes out of date (team changes, policy changes), so you ask with outdated premises.
3. **Settings drift:** adding premises to each tool's/account's settings scatters them; keeping one account's addition reflected in the others is manual work, and the settings slowly diverge.

All three come from premises being scattered across conversations and per-tool settings. The fix: gather them in one place every tool can read.

## Step 1 — Create the entry instruction file in a Git repo

One file (the "entry instruction file") holds the premises common to all organizations/roles, plus routing rules for which deeper file to read for which topic. Keep it in a private Git repository so history, diffing, and AI-driven revision come for free.

## Step 2 — Point every tool at the entry with a few lines

**Claude app (project instructions)** — the AI reads the local file through an MCP server called Desktop Commander:

```text
At the start of work, use Desktop Commander to read ~/path/to/ai-agents/agents/executive-assistant.md and follow its instructions.
Refer to the role-specific instruction files under ~/path/to/ai-agents/agents/ as needed.
```

**Claude Code (repo `CLAUDE.md`)** — read at startup:

```markdown
# AI Agent instructions
This repository manages instruction files for AI agents.
Read agents/executive-assistant.md and follow it.
```

Whatever tool you use, the settings contain **only the pointer lines**, never the premises themselves. Paste the same few lines into every account of every tool; they don't need rewriting months later. When a new tool appears, the pointer lines carry the premises over as-is.

This is the same "one real file + pointer" pattern now common for `AGENTS.md`/`CLAUDE.md` pairing (keep content in one file, make the other a reference), extended from per-repo to per-person across tools and accounts.

## Step 3 — Structure the entry file (four groups)

The author's file has ~10 headings that fall into four role-based groups:

### 1. Your position and what you hand to AI
- Which organizations you belong to, in what position, and the division of labor (e.g., "AI organizes information, drafts, prepares material for decisions; I make the decisions").
- **Organization-detection rules** with two kinds of clues per organization:
  - *Proper nouns* — company/product/client names; if one appears, the org is settled.
  - *Role vocabulary* — the tasks and words that come up in that role (e.g., at the employer: infrastructure, QA, team-status reports; at own company: billing, contracts, accounting).
- Fallback rule: when nothing matches, **ask which organization the request is about** — one question costs less rework than a draft written for the wrong org.

### 2. Rules the AI follows when doing the work
Two categories of what it uses, both pointed to rather than inlined: *information to refer to* (role-specific instruction files, task procedures, where knowledge lives) and *tools* (MCP connectors, available tools) — the entry file only says **where** they are and **when** to use them.

Two always-on behaviors:
- **Record new information on the spot.** With every response, check whether the latest exchange contains (a) *facts* (team members, environment setup, client contacts), (b) *decisions* (adopting a tool, changing policy), or (c) *lessons* (what troubleshooting revealed). If so, append directly to the relevant knowledge file and report in 1–2 lines what was written where; the human can retract.
- **Close out work:** write a work record, add a changelog entry, append improvement notes to related procedure files, then commit and push — all automatically, every time.

### 3. Prohibitions and answer style (always read, never topic-dependent)
- A list of things the AI must **never** do: no finalizing financial figures, no auto-posting to internal chat (stop at a draft), no leaking internal proper nouns into published articles.
- Why here: specialized files are only read per topic, so prohibitions that must hold in *every* conversation live in the always-read entry file.
- Answer preferences: be concise; give 2–3 options with premises when a decision is needed; state uncertainty clearly; put the next action at the top of long explanations; when told "polish this", fix the file directly instead of listing suggestions.

### 4. How to revise the instruction file
The AI usually revises the file too, so the revision rules live inside it: no vague words like "appropriately" in procedures (write concrete commands and file locations), attach sources to rules, keep revisions as dated notes. If any model can read the file and act the same way, you can switch models without re-adapting.

## Step 4 — Route from the entry to deeper files

The entry file is a single file but not everything: per-organization/role procedures and accumulated knowledge are split into separate files in folders by organization and role. Each specialized file gets a one-line description at the entrance; each knowledge file gets a **"when to refer"** clause, e.g.:

```markdown
- knowledge/writing-style-guide.md: writing style rules for articles
  - When to refer: when drafting or polishing an article, or when told to "polish this"
```

One place also instructs the AI to read a **common-mistakes file** (a record of past repeated mistakes) before making proposals — more reliable than repeating the same correction.

## Step 5 — Grow it incrementally, with revision notes

- The file started at ~100 lines (orgs/roles, context rules, pointers, prohibitions, answer style, tools, knowledge-recording rule) and grew to ~400 by adding things **each time something got in the way** — never a big-bang rewrite.
- Let the AI rewrite the file when you state a policy, with a dated revision note, e.g.:

  > (Revised 2026-10-14: Instructed to "record knowledge freely." From now on, do not stop at proposing; append matching information directly and report it at the end of the answer.)

  The note records *when and why* a rule changed, so when old and new instructions contradict, the AI can tell which is newer. The repo changelog carries a short "why" per change.
- Keep only always-needed premises in the entrance; move everything else into guidance files as the file grows.

## What this buys you

- Conversations start at the actual request — no premise re-explanation.
- When something bothers you mid-conversation, have the AI reflect it in the instruction file on the spot; the next conversation starts in the fixed state. This is the author's framing of **harness engineering**: continuously fixing the harness so the same mistake becomes less likely.
- One place to fix a premise → every tool and account inherits it.

## Related KB notes

- [Does the Agent's Map Match the Territory? Architectural Claims in AI Agent Context Files](../../../explanations/developertoolspractices/aicodingagents/explanation-agent-context-files-architectural-claims.md) — arXiv study on how well context-file claims track the actual code (drift risk this pattern mitigates by keeping premises in one reviewed file).
- Complete agents.md and docs set for a React + Vite starter — concrete AGENTS.md example at repo scope.

## References

- [One entry point for AI instructions: keeping the same premises across multiple AI tools and accounts](https://dev.to/aws-builders/one-entry-point-for-ai-instructions-keeping-the-same-premises-across-multiple-ai-tools-and-accounts-19ne) (DEV.to, source article — Day 5 of "A Year with AI")
- [Harness engineering with nothing but Markdown](https://dev.to/aws-builders/harness-engineering-with-nothing-but-markdown-g6b) (same author, companion piece)

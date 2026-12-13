---
title: How to Connect Claude Code to Obsidian With the Official Connector (Agent Skills,
  Not MCP)
diataxis: How-to Guide
domain: developer-tools-practices
topic: ai-coding-agents
source: DEV.to Tech News
source_url: https://dev.to/joancomadran/connect-claude-code-to-obsidian-the-official-connector-4365
date: 2026-12-04
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- how-to
---
# How to Connect Claude Code to Obsidian With the Official Connector (Agent Skills, Not MCP)

Obsidian shipped official **Connectors** for AI agents on 25 November 2026. The key fact most older guides get wrong: the connector is a set of **Agent Skills** in the open-source repo [obsidianmd/obsidian-skills](https://github.com/obsidianmd/obsidian-skills) (MIT, seven skills) — **not an MCP server**. An official Obsidian MCP is on the roadmap with no date; until it ships, "Obsidian MCP" means community projects.

A vault is just a folder of Markdown, so `claude` started in that folder can already read and write notes; the skills add Obsidian's formats (wikilinks, Bases, Canvas) and optional programmatic access (CLI, Headless).

## Step 1 — Install for Claude Code

Two commands from the [Connectors help page](https://obsidian.md/help/connectors):

```bash
claude plugin marketplace add obsidianmd/obsidian-skills
claude plugin install obsidian@obsidian-skills
```

Update later with `claude plugin update obsidian@obsidian-skills`. For other agents: `npx skills add https://github.com/obsidianmd/obsidian-skills`, or copy `plugins/obsidian/skills/` into the agent's skills folder (e.g. `~/.copilot/skills/` for Copilot). The Claude app installs "Obsidian" from its plugin directory; Cursor uses its Marketplace page.

## Step 2 — Know what you installed: the seven skills

| Skill | Purpose | Needs desktop app? |
| --- | --- | --- |
| `obsidian-markdown` | Wikilinks, embeds, callouts, properties | No (format only) |
| `obsidian-bases` | Bases: views, filters, formulas, summaries | No (format only) |
| `json-canvas` | Canvas files in JSON Canvas format | No (format only) |
| `obsidian-cli` | Vault through Obsidian CLI, incl. plugin/theme dev | **Yes** — app running, installer ≥ 1.12.7, Settings → General → Command line interface enabled |
| `obsidian-headless` | Sync & publish with Obsidian Headless | No desktop app; separate install, **Node.js 22+**, open beta |
| `defuddle` | Clean Markdown from web pages | Not bundled — skill asks before npm install |
| `knap` | Markdown templates from JSON/CSV | Not bundled — skill asks before npm install |

Declining the optional npm installs still leaves the three format skills fully working.

## Step 3 — Pick a setup (they overlap; older guides mix them)

| Setup | App running? | Works on a server? | Adds | Main risk |
| --- | --- | --- | --- | --- |
| Claude Code in vault folder | No | Yes | Plain Markdown edits + `CLAUDE.md` conventions | Any file the process can see, incl. `.obsidian/` |
| Official connector skills | Only for CLI skill | Format skills yes; CLI no; Headless yes after install | The seven skills | Notes read by the agent go to your model |
| Obsidian CLI | Yes | No | Search, daily append, templates, tag counts, dev commands | Acts on the open vault; `eval` runs code in the app |
| Obsidian Headless | No | Yes | Sync/Publish without exposing the machine | Open beta; `ob login`; sync = Obsidian Sync |
| Third-party MCP (Local REST API plugin) | Yes | Only if you expose the server | Unofficial MCP tools | The API key reaches the **whole vault** — a wider door than one folder |

Decision rules: format-only work → skills alone, app closed. Driving the live app → CLI with the desktop app open. Server-side agent that must not see the rest of the disk → Headless (the official tool for an isolated agentic vault). You still want MCP when: the host has no Agent Skills support; you need a revocable credential (community Local REST API + MCP server — unofficial); or you need the isolation property above.

## Step 4 — Privacy handling

The connectors send nothing by themselves — but any note the agent reads **joins the conversation and is processed by your model**. Keep model API keys out of the vault, and treat "which notes may enter a cloud model's context" as an ordinary secret-handling decision, not an Obsidian feature.

## Key takeaways

- Official Obsidian connector = **Agent Skills** (`obsidianmd/obsidian-skills`, MIT), installed for Claude Code with `claude plugin marketplace add` + `claude plugin install obsidian@obsidian-skills`; no MCP server involved.
- The three format skills work with the app closed; `obsidian-cli` needs the desktop app (≥ 1.12.7, CLI enabled); Headless is the server/isolation path (Node 22+, open beta).
- Notes read by the agent are sent to your model — keep keys out of the vault and prefer folder-scoped access over whole-vault API keys.

## References

- [Connect Claude Code to Obsidian: the official connector (source article, verified 30 Nov 2026)](https://dev.to/joancomadran/connect-claude-code-to-obsidian-the-official-connector-4365)
- [Obsidian Connectors help page](https://obsidian.md/help/connectors)
- [obsidianmd/obsidian-skills repository](https://github.com/obsidianmd/obsidian-skills)
- [kepano/obsidian-skills — agent skills for Obsidian](https://github.com/kepano/obsidian-skills)
- [Obsidian CLI docs](https://obsidian.md/help/cli) · [Obsidian Headless docs](https://obsidian.md/help/headless)
- [Agent Skills spec clients](https://agentskills.io/clients)

---
title: Give Codex a Code Graph of Your Repo over MCP
diataxis: How-to Guide
domain: developer-tools-practices
topic: ai-coding-agents
source: DEV.to Tech News
source_url: https://dev.to/graphify/how-to-give-codex-a-map-of-your-repo-over-mcp-1h8n
date: 2026-12-15
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- how-to
---
# Give Codex a Code Graph of Your Repo over MCP

Asked "what calls this?" on a large repo, an agent that only sees the open file rebuilds the picture by grepping and opening files one at a time. A **code graph** stores the repo as nodes (functions, classes, files) and edges (calls, imports, inheritance), each with file and line, so the caller list comes back in **one tool call**. This note records the setup pattern and the verification habits that make it trustworthy.

> The walkthrough is written for one hosted product (Graphify), so treat the vendor-specific commands as one instance of a general pattern: any MCP server exposing `callers` / `impact` / `tests_for` tools over an indexed graph will do. The transferable parts are steps 3 and 4.

## Step 1: index the repository

Connect the repo (e.g. via GitHub integration) and wait until it reports **Indexed**. That is the only prerequisite before the agent can query it.

## Step 2: register the MCP server

```bash
codex mcp add graphify --url https://api.graphify.com/mcp
codex mcp login graphify
```

The first command writes the server into `~/.codex/config.toml`; the second opens a browser OAuth flow. Skipping the login leaves the connection unauthenticated and the server rejects it.

Equivalent config (safe to commit for a team, since the token is **not** stored in the file):

```toml
# ~/.codex/config.toml  (or .codex/config.toml for one project)
[mcp_servers.graphify]
url = "https://api.graphify.com/mcp"
auth = "oauth"
```

Pin a default repo by putting it in the URL, so tool calls need not name one (a repo named in the prompt still wins):

```bash
codex mcp add graphify --url "https://api.graphify.com/mcp?repo=owner/name"
```

Two gotchas: add the server by **one** path only — adding it twice duplicates every tool; and a local stdio server needs an **absolute** path to the graph file, because the agent may launch it from a different working directory:

```bash
pip install "graphifyy[mcp]"
graphify update .
codex mcp add graphify -- graphify-mcp /absolute/path/to/repo/graphify-out/graph.json
```

## Step 3: verify the connection instead of trusting it

Start a **new** session so tools load, then `/mcp` to list them. Seeing tools proves the server connected but **not** repo access, so run a live probe:

```text
Use Graphify's list_repositories tool and show the repositories I can access.
If the tool fails, report the error instead of guessing.
```

That final clause is the load-bearing one: without it, an agent whose tool call failed will answer from memory and you will not notice. If `/mcp` reports authentication required, quit the client, re-run the login, and open a fresh session.

## Step 4: ask questions that actually need a graph

Name the tool in the prompt so the agent does not have to guess which one to use. The three high-value shapes:

```text
Use <graph> to give me a map of owner/name: the main areas, how requests reach
the billing service, and the files I should read first. Cite the files for each point.
```

```text
Use <graph>'s impact tool on the function that validates session tokens in
owner/name. List the callers and files that could break if I change its signature.
```

```text
Use <graph>_tests_for on the session token validator in owner/name and list the
tests I should run after editing it.
```

Typical tool families behind these: `query_graph`, `find`, `callers`, `impact`, `tests_for`, plus a `recall` tool for team-saved decisions. Trust the client's live `/mcp` tool list over any list in documentation.

**Discipline that keeps the agent honest:** graph answers cite files and lines — open those lines before acting on them. It costs seconds and catches stale indexes and hallucinated edges.

## When this pays off

- Onboarding into an unfamiliar repo (orientation map with file citations).
- Pre-change blast-radius checks before editing a widely-called signature.
- Selecting the tests to run instead of running the whole suite.

For teams, a hosted/shared graph stays current on every push, so everyone's agents query the same picture; a local graph is preferable when the code cannot leave the machine.

## References

- [How to give Codex a map of your repo over MCP — DEV.to](https://dev.to/graphify/how-to-give-codex-a-map-of-your-repo-over-mcp-1h8n) (original article)
- [Graphify Codex integration docs](https://docs.graphify.com/integrations/codex)
- [Related: turning Click into a 3,498-node code graph for Claude Code over MCP — DEV.to](https://dev.to/graphify/i-turned-click-into-a-3498-node-code-graph-and-plugged-it-into-claude-code-over-mcp-heres-the-4kkc)
- See also `../mcp/` for MCP security hardening notes in this knowledge base

---
title: 'Strands Stash: Giving AI Agents a Filesystem for Context'
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: TheNewStack
source_url: https://thenewstack.io/aws-strands-stash-context/
date: 2026-12-19
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# Strands Stash: Giving AI Agents a Filesystem for Context

An agent often needs just a handful of lines from a document or database, yet the entire tool response ends up in the model's context window. As agents run longer tasks, they consume valuable context space — and tokens — on information they may never use. AWS open-sourced **Strands Stash** (announced 2 Dec 2026) to address this: a stateful workspace that mounts an agent's context sources as *files*, so the agent can read them with tools it already knows (`ls`, `cat`, `grep`, `jq`) instead of burning context on full payloads.

## The problem with the common workarounds

Developers typically fight oversized tool results by truncating them, trimming context windows, or building custom tools per data source. AWS's framing: these workarounds **leave agent state tied to its harness** — a harness's own compaction and memory stay inside that harness, so teams rebuild the context layer every time they switch harnesses.

## How Stash works

A small background daemon runs next to the agent and hydrates configured sources as Markdown and JSON files under **one mount point**. Source files stay *outside* the context window until the agent reads them; Stash sends steering, digests, and compact result views through the integration instead.

Example mount for an ops agent working on incidents:

| Path under `/tmp/ops-context/` | What it holds |
| --- | --- |
| `_sources/` | One descriptive page per source, including how to read and search it |
| `agentcore-memory/incidents/` | Records of past incidents, grouped by namespace |
| `gateway/bedrock-knowledge-bases/runbooks/` | Knowledge-base passages the agent found |
| `mcp/ticketing/_tools/` | One JSON schema file per tool |
| `mcp/ticketing/_tools_results/get_ticket/` | Call metadata and each result file that fits the mount limits |
| `local/memories/` | Notes the agent saved for later sessions |

The key property is **progressive disclosure**: when a tool returns a large volume of data, Stash saves the full result to a file (provided it fits the configured storage limits) and hands the agent a short preview plus the file path. The rest stays on disk until needed — an agent querying order records can isolate refunded orders with `grep` instead of sending every record to the model.

## Capabilities

| Capability | What it does |
| --- | --- |
| One interface | Every source is a folder and a `_sources/` page |
| Hydration | Each source picks what a session starts with |
| Progressive disclosure | Compact views first; full result files stay on disk when they fit mount limits |
| Managed workspace | Refresh, expiry, and compaction keep the mount bounded |
| Local memory | Notes that outlive a compaction (and persist across sessions/harnesses) |
| Feedback loops | Turns and notes can go back to a writable source |

Because the context lives in a filesystem independent of the harness, an agent can share its workspace with sub-agents where supported, and notes/memory persist **across sessions and across different harnesses**.

## Integrations and installation

- **Harnesses**: Claude Code, Codex, and Kiro connect via `stash attach`; Strands agents in Python and TypeScript use the `StrandsStash` memory manager. Each harness reads the mount through the `stash` MCP server or its shell.
- **Sources**: first-party integrations for Amazon Bedrock AgentCore Memory, Bedrock Knowledge Bases, web search, and AWS Context (via Bedrock AgentCore Gateway); any MCP server by URL or command; additional stores via plugins.
- **Install** (v0.1 preview, **Apache 2.0**, no separate charge — you pay only for the services the agent uses; Linux and Apple silicon Macs):

```bash
npm install -g @strands-agents/stash   # or: pipx install strands-stash
stash configure   # guided setup of context sources
stash attach      # connect the chosen harness
```

A standalone installation script is available on GitHub, and AWS's quickstart requires **no AWS account**. Stash runs on single-tenant compute only (a laptop, a container, an AgentCore Runtime session, or a Strands Box sandbox); one local daemon can serve several mounts, but a shared multi-user instance is not supported.

## When it fits — and when it doesn't

AWS's own guidance: use Stash when your agent works across **several** context sources, gets documents or tool results too large to keep in every model call, searches and returns to earlier results during long tasks, runs the same context workflow in more than one harness, or sends what it learned to durable memory. For **short tasks with small results**, direct tools are the simpler path — reading `_sources/` pages adds overhead such tasks don't need. The docs suggest deciding empirically: run one task with and without Stash and measure.

## Broader context: AWS's agent-cost push

Stash is one piece of a coordinated effort to cut agent operating costs at every level:

- **Strands Evals harness optimization** (same week): automates tuning system prompts, tool descriptions, skills, and other harness settings against your own test cases. In a simulated telecom customer-service benchmark, AWS lifted Claude Haiku 5.5's task success rate from **60% to 99%** while cutting token costs by **16%** — though other benchmarks showed accuracy gains sometimes cost more tokens.
- **Rust port of Strands Harness + SDK** (developer preview): on AWS Lambda, median cold starts of **50 ms** vs **635 ms** for TypeScript and **2,428 ms** for Python, at roughly a quarter of the memory. Notably, AWS built the Rust implementation *using* Strands Factory, its open-sourced autonomous dev system.
- **Strands Decider v2** (previous week): open-weight models for routine agent decisions, avoiding larger-model calls.

The pattern behind all of it: Stash moves context *out of the window*, harness optimization makes the prompts cheaper, Rust makes the runtime cheaper, and Decider routes cheap decisions to small models.

![Strands Stash architecture](./explanation-strands-stash-context-as-files-workspace.svg)

## Related notes

- [AWS Strands Harness — A Local-First, Model-Agnostic Agent Harness](../localaiagents/explanation-aws-strands-harness-local-first-agent.md) — the sibling harness Stash extends

## References

- [AWS open-sources Strands Stash so Claude Code and Codex can pull context from a single folder (The New Stack, Paul Sawers, 4 Dec 2026)](https://thenewstack.io/aws-strands-stash-context/)
- [Strands Stash overview documentation](https://strandsagents.com/docs/user-guide/stash/overview/)
- [Introducing Strands Stash (AWS Strands blog)](https://strandsagents.com/blog/introducing-strands-stash/)
- [strands-agents/stash on GitHub](https://github.com/strands-agents/stash)
- [Strands Stash quickstart](https://strandsagents.com/docs/user-guide/stash/quickstart/)

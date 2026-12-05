---
title: AWS Strands Stash — A Filesystem for Agent Context (Memory, MCP, Knowledge
  Bases as Files)
diataxis: Explanation
domain: developer-tools-practices
topic: local-ai-agents
source: TheNewStack
source_url: https://thenewstack.io/aws-strands-stash-context/
date: 2026-12-05
keywords:
- knowledge-base
- local-ai-agents
- developer-tools-practices
- explanations
---
# AWS Strands Stash — A Filesystem for Agent Context (Memory, MCP, Knowledge Bases as Files)

AWS open-sourced **Strands Stash** in early December 2026: a tool that gives AI agents a way to manage their context through the filesystem. It is the latest addition to the Strands family (Strands Agents SDK → Strands Harness → Strands Stash), and it works with third-party harnesses like **Claude Code** and **Codex**, not just AWS's own.

## The problem: agent state gets locked inside its harness

Developers managing long-running agents typically resort to truncating tool results, trimming context windows, or building custom tools for each data source. Those workarounds "leave agent state tied to its harness": a harness's own compaction and memory stay inside that harness, so teams rebuild the entire context layer when they switch harnesses.

## Context as files

Stash extends the filesystem interface agents already know to cover external context sources:

- A small **background program** runs alongside the agent and makes information from **memory stores, knowledge bases, MCP servers**, and other sources available as **Markdown and JSON files in a single directory**.
- Each source gets its own subfolder plus a descriptive page under `_sources/` explaining what it contains and how to access it. New sources are added via a few lines of configuration or plugins.
- When a tool returns a large result, Stash saves the full result to a file (within configured storage limits) and gives the agent **a short preview plus the file path**. The rest stays outside the context window until needed.
- Agents navigate it with ordinary shell commands — `ls`, `cat`, `grep`. Example from AWS: an agent querying customer order records can isolate refunded orders with a grep instead of sending every record to the model.

Because the context lives in a plain filesystem independent of the harness, notes and memory **persist across sessions and across different harnesses**, and (where supported) an agent can share its workspace with sub-agents.

## Integrations and installation

Built-in integrations: AWS **Bedrock AgentCore Memory** and **Bedrock Knowledge Bases**, plus general **MCP server** support. Harness integrations ship for Claude Code, Codex, Kiro, and Strands Agents.

```bash
# Node.js
npm install -g @strands-agents/stash
# or Python
pipx install strands-stash

stash configure   # guided setup of context sources
stash attach      # connect your chosen harness
```

Stash is in **preview for Linux and Apple silicon Macs**; AWS published a quickstart that does not require an AWS account. Source: [github.com/strands-agents/stash](https://github.com/strands-agents/stash).

## When it does NOT help

AWS explicitly notes Stash won't benefit every agent: for short tasks with small tool results, the overhead of navigating a filesystem outweighs the benefits. It is aimed at long-running agents whose context would otherwise overflow or be lost on harness switches.

## Broader Strands context (same week)

- **Strands Evals** gained *harness optimization*: automated tuning of system prompts, tool descriptions, skills, and other harness settings against your own test cases. In one telecom customer-service benchmark, Claude Haiku 5.5's task success rose from 60% to 99% while token cost dropped 16% (other benchmarks showed accuracy gains sometimes costing more tokens).
- **Strands Harness + SDK in Rust** (developer preview): median Lambda cold start of **50 ms vs 635 ms (TypeScript) and 2,428 ms (Python)**, with roughly a quarter of the memory — targeting serverless, robotics, and edge devices. Notably, AWS built the Rust port using **Strands Factory**, its autonomous software development system, also open-sourced that week.
- **Strands Decider v2** (open-weight models) handles routine agent decisions without calling larger LLMs.

## Related notes
- [AWS Strands Harness — A Local-First, Model-Agnostic Agent Harness](explanation-aws-strands-harness-local-first-agent.md) — the sibling harness Stash extends

## References
- [AWS open-sources Strands Stash so Claude Code and Codex can pull context from a single folder (The New Stack, Paul Sawers)](https://thenewstack.io/aws-strands-stash-context/)
- [Introducing Strands Stash (Strands blog)](https://strandsagents.com/blog/introducing-strands-stash/)
- [Strands Stash user guide](https://strandsagents.com/docs/user-guide/stash/overview/)
- [Strands Stash quickstart](https://strandsagents.com/docs/user-guide/stash/quickstart/)
- [github.com/strands-agents/stash](https://github.com/strands-agents/stash)

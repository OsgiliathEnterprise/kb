---
title: 'Cloudflare Artifacts: Repo-Per-Task Git Storage for AI Agents (40M Repos,
  500k Created Daily)'
diataxis: Explanation
domain: cloud-infrastructure
topic: agent-platforms
source: TheNewStack
source_url: https://thenewstack.io/cloudflare-artifacts-git-repos/
date: '2026-12-11'
keywords:
- knowledge-base
- agent-platforms
- cloud-infrastructure
- explanations
---
# Cloudflare Artifacts: Repo-Per-Task Git Storage for AI Agents

## Overview
Cloudflare's **Artifacts** — a Git-compatible storage platform launched April 2026 — passed **40 million repositories** (5× in 90 days), processing ~**1.5 billion operations/month**, with **500,000+ repositories created daily** (750k peak day). Now generally available, including on the free tier. The driver: AI coding agents that treat a Git repo as disposable scratch state per task, not a long-lived artifact.

## The repo-per-task pattern
Early agent setups gave each agent a Git worktree inside one shared codebase. Artifacts customers instead do:

> "Instead of everyone working inside one giant codebase, platforms and agents are spinning up repositories on demand: a new repo for every project, every agent session, and every task." — Kozlov, Piasecki, Moradiya (Cloudflare engineering)

Scale characteristics of this workload:
- **Median repo size: 120 KB** — tiny, short-lived objects.
- **>60,000 forks/day**, usually reusing starter templates for agent tasks; **shallow forks** let agents start from the same commit without inheriting full history.
- **Per-repo Durable Object**: each repository gets its own Cloudflare Durable Object with independent compute + SQLite storage; no compute cost while idle.
- **Direct reads skip the sandbox**: `readFile`-style functions via Workers bindings hit data without provisioning a code-execution sandbox — 30M daily operations (200× since September) at ~42 ms median latency.
- **Auth is the #2 operation class**: hundreds of millions of short-lived tokens/month, each **scoped to a single repository**, so a leaked credential cannot expose other repos.
- **Pricing signal**: paid tier includes 100,000 repos/month; $0.01 per extra repo; storage and operations billed separately.

## The gitty → gitty-js rewrite (language wasn't the lever)
- v1: Git engine **`gitty`** written in **Zig**, compiled to a ~100 KB WebAssembly binary — chosen for memory control inside the **128 MB per-Durable-Object limit**.
- v2: rewritten in **TypeScript** as **`gitty-js`**, still within 128 MB — because it **streams Git objects directly into SQLite** instead of loading whole packfiles into memory.
- Takeaway (Emad Ibrahim): *"The lever wasn't the language. Pushes stream into storage, so memory tracks one object's size, not the push's. Fix the data flow first."*
- Migration: both engines ran behind a feature flag; tens of millions of repos moved over **without a data migration**.

## Architecture lessons
1. **Agent-native storage sizing**: at 120 KB median and per-repo idle compute of zero, per-repo isolation (one DO each) is affordable — patterns rejected for human-scale repos work at agent scale.
2. **Reads are the hot path for agents**: agents often inspect repo content without wanting to execute code, so first-class data APIs (no sandbox spin-up) dominate operation counts.
3. **Credential blast radius**: mint per-repository, short-lived tokens rather than account-wide Git credentials.
4. **Data flow beats language choice** for memory ceilings: streaming writes into SQLite removed the constraint that motivated Zig/WASM.

## References
- Original article: [The New Stack — Cloudflare now creates 500,000 Git repositories a day](https://thenewstack.io/cloudflare-artifacts-git-repos/)
- Cloudflare engineering post: [Scaling Artifacts to 40 million repos](https://blog.cloudflare.com/scaling-artifacts-to-40-million-repos/)
- Artifacts docs: [developers.cloudflare.com/artifacts](https://developers.cloudflare.com/artifacts)
- Related in vault: `ai-infrastructure/agent-infrastructure/`, `cloud-infrastructure/edge-compute/`

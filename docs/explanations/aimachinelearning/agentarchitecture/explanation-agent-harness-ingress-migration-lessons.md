---
title: The Harness, Not the Model, Made a 7,200-Ingress AI-Agent Migration Safe
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: DEV.to Tech News
source_url: https://blog.danielhfong.com/posts/2026-12-06-we-let-ai-agents-run-our-ingress-nginx-migration
date: 2026-12-07
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# The Harness, Not the Model, Made a 7,200-Ingress AI-Agent Migration Safe

Daniel H. Fong's team (FeedMe) let AI agents migrate **~7,200 Ingresses across 34 controller instances (~500 pull requests)** off the retired ingress-nginx onto Envoy Gateway on their AWS clusters. Production stayed up. His conclusion: *"The model wrote the pull requests. The harness decided which ones were safe to merge."*

This is the production case study behind the harness-design notes already in this folder ([anatomy of an agent harness](explanation-anatomy-of-an-agent-harness.md), [harness design for coding agents](explanation-harness-design-coding-agents.md)) — here the stakes were entry points to production, and the harness is specified concretely enough to copy.

## The upside-down pyramid (Lauren Tan, "All Code Is Slop (Except Mine)")

An inverted pyramid ordered by cost, widest = cheapest leverage:

```
        ┌─────────────────────────────┐  ← human review (narrow tip, expensive)
        │ prose: rules files, AGENTS.md│
        │ verification                 │
        │ static analysis: lints, types│
        │ CI, tests                    │
        ▼ codebase: API design,        │  ← wide base: make the right
          architecture, structure      │    change the DEFAULT
```

Agents write good code only when the environment makes the correct thing the default. Every agent correction must convert into a **deterministic check**, not another line of instructions: *"every time we correct our agents, it turns into one of these deterministic checks."*

![Inverted pyramid and five harness principles](explanation-agent-harness-ingress-migration-lessons.svg)

## The five principles

1. **Put everything into code.** A rule in a document is a suggestion; a rule in a check is a fact. For infra this precedes any check: the change must be a file change in git — nothing can check a command typed into a cluster, and nothing records why it ran.
2. **Every check fails with its fix.** One line: what is wrong, how to fix it, why the rule exists (plus a source pointer for the human). The agent doesn't need to understand the subsystem, just follow the fix. Real output: `fail.yaml K8S001 container worker in Deployment payments-worker has no resource requests or limits. Fix: set resources.requests and resources.limits for cpu and memory... Source: docs/case-study.md#guard-catalogue`
3. **Never pass what you did not check.** Report it as `UNCHECKED` — never folded into pass, never failing the run either; it stands in the summary where nobody can miss it (`1 passed, 1 failed, 1 unchecked`). A two-state harness will eventually call something nobody checked a pass — "at the worst possible moment, politely, in a summary a tired human skims."
4. **Human time goes into the plan, and only the plan.** Agents do and review everything after it.
5. **Every surprise becomes a guard, a rule, or nothing.** If a file can show it → guard. If it needs judgment → written rule with its reason. Otherwise record nothing. The harness grows only where reality bit it.

## What "into code" means for infrastructure

- **kubectl is banned as a deploy path** (Kelsey Hightower: *"kubectl is the new ssh"*). GitOps with Argo CD: a cluster change is a pull request to the gitops repo. First repo rule: **"Never kubectl apply or edit a managed object. Change git and let Argo sync."**
- kubectl survives only as **runtime verification**: agents get read-only grants (logs, events, status), nothing that mutates.
- Goal: *a deterministic check should not need an agent at all* — a test, admission policy, or telemetry query answers on its own.
- **Repo layout rebuilt for an agent reader**: before, tool config lived scattered (`kustomize/controllers/<tool>/<cluster>/`, `docs/`, `scripts/`); after, **one cluster, one folder** (`clusters/production/systools/external-dns/`, per-cluster `config/`, `access/`, `admission/`, `.github/guards/`, `AGENTS.md`) — because an agent starts every session with no tribal knowledge, only what the files show.
- Their scale of guards: **31 guards + 8 admission policies** — grown one surprise at a time, not designed upfront.

## The plan file is the load-bearing artifact

The migration ran on a single plan file containing: **facts; a numbered, dated decision ledger (140 decisions by the end); every step with machine-checkable "done when" criteria; recovery named in advance per step; an explicit list of what the plan does NOT cover; a surprises log**. The agent interviews the human up front, one question at a time. Steps lacking a checkable "done when" or a named recovery **come back to the human** (removing nginx did). Every agent mistake sat in a gap between checks — and each one closed a gap.

Reference implementation (guards, plan template, three-state verifier, fixtures): [seshikanthguduri/agent-harness](https://github.com/seshikanthguduri/agent-harness). Caveat the author states honestly: **guards check shape, not intent** — a change can pass every guard and still be the wrong change. That is what the plan (and the human's hour at the top of the work) is for.

## The main lesson

> **An agent can act alone only as far as you can check its work.**

Everything else in the harness — structure so the right change is easy, checks carrying their own fixes, criteria written before work starts, a report that refuses to round unchecked up to done — is machinery for extending that distance. The model keeps getting better; that was never the bottleneck.

## References

- Daniel H. Fong: [We Let AI Agents Run Our ingress-nginx Migration. Here's the Harness That Kept Production Up](https://blog.danielhfong.com/posts/2026-12-06-we-let-ai-agents-run-our-ingress-nginx-migration)
- Lauren Tan, AI Engineer Code Summit: [All Code Is Slop (Except Mine)](https://www.youtube.com/watch?v=O_zcc6Xl12g)
- Reference implementation: [agent-harness on GitHub](https://github.com/seshikanthguduri/agent-harness)
- DEV.to discussion: [The Model Did Not Make It Safe. The Harness Did.](https://dev.to/seshikanthguduri/the-model-did-not-make-it-safe-the-harness-did-3104)

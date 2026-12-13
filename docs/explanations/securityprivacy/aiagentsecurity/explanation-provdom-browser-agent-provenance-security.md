---
title: 'What the DOM Forgets: Provenance, Relevance, and Browser-Agent Security'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: What the DOM Forgets: Provenance, Relevance, and Browser-Agent Security
  (arXiv:2612.15715)'
source_url: https://arxiv.org/abs/2612.15715
date: 2026-12-11
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# What the DOM Forgets: Provenance, Relevance, and Browser-Agent Security

## Overview
Browser agents run on browsers tuned for human limits — fast, interactive, and deliberately throwing away information humans couldn't use anyway (like **which script origin created or edited each element**). This paper argues agents face different trade-offs and proposes **ProvDOM**, an agent-optimized browser layer that recovers per-element edit provenance and filters task-irrelevant content before the agent sees it.

## Problem Statement
Because the DOM drops actor/edit history, agents fed a human-oriented page representation are blind to multi-principal composition. The authors define a new attack class, **In-Page State Forgery**: an attacker (e.g., a third-party script) rewrites task-relevant portions of the page to steer the agent's decisions — succeeding at 72.7–96.4% undefended.

## Key Contribution
Two-step defense:
1. **Provenance tracking**: instrument the browser's execution runtime to record which actors (script origins) created/edited each element — transparent to the webpage.
2. **Task-conditioned relevance scoring**: score which page content the user's task actually needs and filter the rest out before it reaches the agent.
This lets the system detect the signature case — a third-party script directly editing first-party content.

## How It Works (enriched)
- **Execution provenance ≠ IFC**: ProvDOM tracks *which code unit directly performed each DOM operation* (created_by origin + ordered edited_by origin sequence), not which data influenced a value — far cheaper than full information-flow instrumentation.
- Built on **PageGraph** (Brave): the browser-level execution graph of script executions + DOM operations provides the evidence; ProvDOM resolves each actor to a **resolved origin** and attaches per-node mutation metadata (text replacement vs attribute update vs insertion/removal).
- **Trust policy**: exact-origin rule — a node is trusted only if created by the top-level origin AND every later edit was also top-level.
- **Four attacks studied**: Action Hijacking (rewrite href, keep text), Evidence Manipulation (value: price $239→$59; label: "Reserve Now!"→"View Rates"), Availability Manipulation (disable task-required button, pointer + keyboard).
- **Five enforcement policies** (same labels, different handling): Annotate (fails — agent follows hijacked link anyway), Drop (fails on availability attacks), Quarantine, **Guarded Quarantine** (restores trusted control behavior + safe accessible names — strongest), +Relevance Filtering.
- Eval: 12 WebArena-Verified shopping tasks, custom agent loop over BrowserGym/CDP, GPT-5.6 Luna backbone + separate GPT-5.4 mini restricted reader.

## Results
Four In-Page State Forgery attacks on WebArena-Verified shopping tasks: the strongest enforcement policy cuts attack success from **72.7–96.4% → at most 10.5%**, while benign task success stays at **79.2%** (vs 84.7% undefended).
- Baseline UCM (structure/region-based trust) fails: ASR 69.2–100%, benign TSR crashes to 51.4% — in-place third-party edits of first-party nodes are invisible to region heuristics.
- Key lesson: **provenance must drive enforcement, not agent judgment** — Annotate mode correctly flags every manipulation yet ASR stays 70–98%.
- Known gap: ProvDOM does not cover **node removal** (labels attach to the final DOM; a fully removed first-party node leaves nothing to label).

## Relevance to Our Domain
Directly applicable to our browser-internals and agent-security coverage: agent browsers should not inherit the human-optimized information diet; per-element provenance is a missing primitive for injection defense in every agent that touches the web.

## References
- Paper: https://arxiv.org/abs/2612.15715
- Related in vault: `security-privacy/ai-agent-security/`, `developer-tools-practices/browser-internals/`

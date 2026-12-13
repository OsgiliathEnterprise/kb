---
title: 'Typed Plans, Lightweight Judges: Rethinking Representation and Verification
  in Tool-Calling Agents'
diataxis: Explanation
domain: ai-infrastructure
topic: agent-infrastructure
source: 'arXiv: Typed Plans, Lightweight Judges: Rethinking Representation and Verification
  (arXiv:2612.17231)'
source_url: https://arxiv.org/abs/2612.17231
date: 2026-12-11
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- explanations
---
# Typed Plans, Lightweight Judges: Rethinking Representation and Verification in Tool-Calling Agents

## Overview
A counterpoint to "add a big reviewer model to check every tool call." The paper argues that the two dominant ways of hardening tool planning — **a heavyweight LLM reviewer on every provisional call**, or **graph/search-structured planning** — are both expensive and, worse, **non-deterministic** (an LLM reviewer can hallucinate: approve a wrong plan, break a correct one, unpredictably). It proposes a JEV-based architecture that buys certainty at a fraction of the cost using a **small planner + a decision-only verifier + escalation**.

## The Architecture (three tiers)
1. **Qwen3-4B planner** writes a **typed intermediate representation (IR)** of the plan: explicit data references, return types, and a safe/danger tag per step. The typing is the key representational choice — it is machine-checkable, unlike free-form plans or graphs.
2. **JEV (decision-only verifier)** screens the plan *before* execution and *each step after* it. It is not a language model generating critiques: it returns **label probabilities**, applied with a fixed threshold. Decision-only + thresholded = cheap and predictable.
3. A **27B editor + judge** runs **only when JEV flags a problem** — the expensive model is the exception path, not the common path.

## Results vs Reinforced Agent (GPT-4o planner + o3-mini reviewer) on BFCL
- **BFCL Non-Live relevance: 91.2 vs 91.8** (the 4B planner essentially matches the reviewer system; both beat GPT-4o alone at 90.9).
- **9.5× fewer reviewer calls** — escalation instead of per-call review.
- **Harm 0.6% vs 11.7%** (19× less), **help:harm ratio 9.1:1 vs 3.1:1** (2.9× better). The harm metric is where LLM-reviewer hallucination shows up: the big reviewer actively breaks good plans.
- **LoRA tuning the 4B planner raises relevance to 94.9** — the planner is cheap enough to fine-tune per domain.
- **Representation matters independently of verification**: the typed IR is broken less by the reviewer than a graph plan (help:harm 9.1:1 vs 3.7:1).
- Similar performance carries to **TaskBench and τ²-bench**.

## Why It Works (the conceptual takeaway)
Two separations do the work:
- **Generation vs decision**: the verifier never generates text, it classifies — a 4B-scale classifier with a calibrated threshold is more predictable than a frontier model doing open-ended review.
- **Representation vs reasoning**: pushing structure into the plan (types, data references, safety tags) moves verification from "understand the plan" to "check the IR," which is where determinism lives.

## Relevance to Our Domain
- Direct blueprint for **production tool-calling agents where per-call GPT-4-class review is unaffordable** (our agent-infrastructure / MCP notes): typed-IR planner + thresholded classifier + escalation is a deployable pattern.
- The 19× harm reduction reframes reviewer models as a *risk source*, not just a cost — worth citing whenever "add a critic model" is proposed as the default guardrail.
- The help:harm framing (does the verifier help more than it hurts?) is a useful acceptance metric for any agent verification layer we build.

## References
- Paper: https://arxiv.org/abs/2612.17231 (cs.AI, cs.CV, cs.MA)
- Related in vault: `ai-infrastructure/agent-infrastructure/how-to-docker-mcp-gateway-profiles-per-agent-toolsets.md`, `developer-tools-practices/verification-evaluation/` topic

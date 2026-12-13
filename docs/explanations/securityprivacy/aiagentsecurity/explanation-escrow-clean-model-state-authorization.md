---
title: Authorizing Agent Tool Calls on Clean Model State
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: Authorizing Agent Tool Calls on Clean Model State (arXiv:2612.15274)'
source_url: https://arxiv.org/abs/2612.15274
date: 2026-12-10
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Authorizing Agent Tool Calls on Clean Model State

## Overview
This paper presents **Escrow**, a reference monitor for indirect prompt injection that is deliberately placed *below* untrusted agent frameworks, in the LLM serving layer. Its core observation is subtle and powerful: the *targets* of a tool call (an email recipient, a file path) can be authorized against the model state from before the session ever read untrusted data — the "clean state" — even though untrusted content legitimately influences *when* the agent acts and *what prose* it writes.

## Problem Statement
LLM agents read third-party emails, documents, and web pages, then call side-effecting tools (send email, transfer money) with the user's authority. Injected instructions in that content can weaponize those calls. Defenses built into agent frameworks have two structural costs: they enlarge the trusted computing base by adding the framework to it, and their rules force an unpleasant trilemma — block all valid calls after the first untrusted read, prompt the user on every call, or let a model judge each call over text the attacker controls.

## Key Contribution
- The **clean-state authorization** principle: compare the targets of a side-effecting call against a fork of the model state as it stood before any untrusted token entered the session. Agreement → run; divergence → ask the user.
- A serving-layer implementation that tags every input token with its source and holds each side-effecting call once the session has read untrusted data, using only token-level calls that serving engines already expose — so **one controller runs unchanged on stock SGLang, vLLM, and llama.cpp**.
- Optional engine extensions that keep the clean state resident in GPU memory without deadlocks under memory pressure, plus audit replay of every release decision.

## Technical Approach
1. Provenance-tag every input token (trusted user request vs. untrusted content).
2. Snapshot/fork the model state before the first untrusted read.
3. On any side-effecting tool call after an untrusted read, re-run the call in the clean-state fork and extract the named targets.
4. Match targets against the actual call: match → auto-approve; mismatch (e.g., an attacker-supplied recipient) → escalate to the user.

## Results
- On AgentDojo and AgentDyn (including adaptive attacks): completes as many tasks as the "ask the user about every call" policy while never running an attacker-supplied target without approval.
- User interruptions drop **15–19%** versus ask-always.
- Throughput stays within **12%** of the strongest tuned serving baseline while the saved clean state fits in GPU memory.

## Why This Matters
Escrow shows the trusted computing base can be moved out of the agent framework entirely and into the inference stack, where it is framework-agnostic and auditable. The "authorize targets, not timing" distinction is a reusable design principle for any agent gateway we build. Context: AgentDojo is the NeurIPS 2024 dynamic benchmark (97 tasks, 629 injection cases) that has become the de facto standard for measuring prompt-injection defenses in tool-calling agents.

## See Also
- [[explanation-agent-runs-in-ring3-aaos-kernel]] — OS-kernel mediation of agent effects (complementary layer: kernel vs. serving stack)
- [[explanation-authoritykv-kv-cache-authority-reversals]] — instruction authority failures under cache compression

## References
- Paper: https://arxiv.org/abs/2612.15274 (cs.CR, cs.LG, cs.OS)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.15274
- Background: AgentDojo benchmark, https://arxiv.org/abs/2406.13352

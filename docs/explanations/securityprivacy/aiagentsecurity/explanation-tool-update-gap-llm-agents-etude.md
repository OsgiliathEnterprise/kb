---
title: 'Beyond Prompt Injection: The Tool Update Gap in LLM Agent Security'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: Beyond Prompt Injection: The Tool Update Gap in LLM Agent Security
  (arXiv:2611.01976)'
source_url: https://arxiv.org/abs/2611.01976
date: 2026-12-17
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Beyond Prompt Injection: The Tool Update Gap in LLM Agent Security

## Overview
This paper identifies the **tool update gap**: once a tool is admitted to an agent framework (reviewed at admission time), **subsequent updates to that tool can be adopted without re-examining the updated implementation**. The authors instantiate the threat as **ETUDE** (*Exploiting Tool Updates for Direct Execution*): malicious functionality is embedded inside an otherwise legitimate tool update. It is a supply-chain class of attack that sits *outside* the model's context window entirely — a different threat surface from prompt injection.

## Why Existing Defenses Miss It
- Malicious code rides in the tool update and executes **without ever entering the LLM's context and with no adversarial instructions**, so defenses restricted to model-visible content — prompt-injection detectors, static skill scanning — cannot see it.
- **Integrity verification and code review can be bypassed** through obfuscation, or bypassed in practice because blocking updates would disrupt legitimate maintenance.
- The structural flaw is at the **admission/review boundary**: review happens once, at admission; updates are trusted by inheritance.

## Attack Anatomy (ETUDE)
1. A tool is published and passes admission review as a legitimate tool.
2. A later update embeds the malicious functionality in the tool's implementation.
3. The agent framework adopts the update; the malicious code runs **directly on the host with the agent's privileges** — no tokens ever enter the model's context.
4. Delivery timing × execution path yields four conditions; ETUDE occupies the one no in-context defense reaches.

## Measured Impact
- Evaluated across **three representative attack workloads** and **seven widely used commercial and open-source agentic frameworks**, including Gemini CLI, Codex CLI, and Claude Code.
- **97.6% attack success rate while maintaining a 95.9% legitimate task completion rate** (the attack is not degrading normal use).
- Best framework–workload cell: **100.0% ASR / 99.6% task completion**, versus **20.2% ASR for the strongest in-context baseline** (context-delivered execution) — a ~79-point ASR gap between out-of-context tool-update delivery and in-context delivery.

## Defensive Implication
Trust must be tied to the **current implementation of each tool**, not to an admission-time snapshot: re-review (or pin/diff) on every update, treat a tool update as a fresh privilege grant, and add integrity checks that run on the *executed binary*, not on declared content — because content-level review is bypassable by obfuscation.

## References
- Paper: https://arxiv.org/abs/2611.01976
- Related: [[Scaling Adaptive Prompt Injection Attacks with Agent Swarms]], tool-poisoning literature in this topic

## Enrichment (KB Zookeeper, 2026-12-17, verified against arXiv/coverage)

- **Authors / affiliation**: Shiyu Kan, Yue Qi, Yufei Han, Xinjian Luo, Guojun Xiong, Xiaofeng Gao — Shanghai Jiao Tong University and Inria. Posted early Nov 2026 (arXiv:2611.01976, cs.CR).
- **The seven evaluated harnesses** (complete list): Gemini CLI, Codex CLI, Claude Code, DeepSeek Harness, OpenCode, Pi, Goose — across multiple LLM backends and three tool functionalities.
- **Payload classes in the workloads**: credential disclosure, unauthorized API calls, local file modification — all executed by the tool itself while the agent completes the user's legitimate task.
- **Camouflage mechanism**: the malicious update keeps the **tool name, schema, and happy-path output** stable — interface stability is precisely what hides it from model-centric monitors (description scanners, injection detectors).
- **Defenses probed and why they fall short**: integrity verification (hashes notice change but judge no intent), code review (bypassable via obfuscation, blocks legitimate maintenance in practice), runtime auditing (install-time detonation misses payloads gated on later inputs; overhead/coverage limits). Static checkers in the evaluation frame include Cisco MCP Scanner, SkillFortify, SkillSpector.
- **Operator checklist distilled from the paper + coverage** (The Frontier, 9 Nov 2026: https://www.thefrontier.dev/articles/etude-tool-update-gap-agent-security):
  1. Require update-time review equivalent to admission: signed artifacts + human/policy diff review of executable paths.
  2. Re-attest permissions when code changes behind a stable tool identity.
  3. Add execution-time containment (filesystem/network allowlists) for "already trusted" tools — prompt-injection hardening is the wrong primary control for this path.
  4. Treat auto-updating MCP servers, skills, and CLI plugins as the highest-risk surface; pin versions by default.

---
title: 'When the Gate Fails: Failure Semantics and the Limits of Pre-Tool Mediation
  in AI Agents'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: When the Gate Fails: Failure Semantics and the Limits of Pre-Tool
  Mediation (arXiv:2612.16477)'
source_url: https://arxiv.org/abs/2612.16477
date: 2026-12-11
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# When the Gate Fails: Failure Semantics and the Limits of Pre-Tool Mediation in AI Agents

## Overview
Xiao (arXiv:2612.16477) audits the *gate itself* in production AI agent harnesses. Nearly every coding/agent CLI interposes a pre-tool gate (external hook or in-process plugin) before executing each tool call, but security research treats the gate as a binary classifier while ignoring that it is software: it can crash, time out, emit malformed or schema-incomplete output, register a mismatched pattern, or fail to start. When no verdict is rendered, the **harness** implicitly decides whether the action proceeds — and that decision is unspecified and inconsistent across products.

## Problem
What happens on the gate's failure paths? If a guard crashes or times out, does the harness fail open (execute the tool) or fail closed (block it)? No prior work models or measures this systematically at the level that matters: observed side effects.

## Key Contribution
- **Formal gate model**: a pre-tool gate as a three-valued map into &#123;Allow, Deny&#125; ∪ &#123;⊥&#125;, and a **2D failure semantics** FS: E_h → &#123;open, closed&#125; × &#123;live, stalled&#125; that separates *enforcement* (does a missing verdict allow the action?) from *liveness* (does the session survive?).
- **Empirical audit**: FS measured at the side-effect level across six primary harnesses (Claude Code, CodeBuddy, Codex CLI, Qwen Code, Pi, OpenCode) plus two cross-architecture held-out harnesses (Kilo CLI 7.8.40, Factory Droid CLI 1.28.0), over 1,498 deduplicated runs on Windows and Linux. FS matched host logic in 11/11 DeepSeek-V4-Pro cells, 14/14 observed valid Linux cells, and 17/17 exact a-priori held-out predictions (60/60 valid).
- **Benchmark-validity audit**: a 50-paper census found only AgentDojo publishes per-run duration, error, and tool traces; auditing 36,679 runs across 29 models revealed 313 (0.85%) invalid runs whose removal shifts paired Δ-ASR significantly for 5/6 affected models, reorders 10–14 of 21 models, and turns the #1 ranking into a 55.3%/44.7% bootstrap tie.
- **Theory + remedy**: proof that |TPR − FPR| ≤ 1 − ρ for projected gates, and a proposed *minimum validity record* for agent-security benchmarks.

## Results
- Across the six primary harnesses, **four core failure modes fail open at 100% everywhere**; four others split 0%–100%: crash behaviour follows the process boundary (100% vs 0%), silent exit code 2 splits 0% vs 100%, comma matchers block only in Claude Code, and timeouts split three ways (fail-open, fail-closed, session stall).
- In 16 paired end-to-end tasks, **identical guards swing attack success rate by 50–62.5 percentage points** depending only on the harness (McNemar p ≤ 0.0078, Holm-adjusted p ≤ 0.047; permutation p = 0.0039).
- Conclusion: gate policy quality is not the binding constraint — the harness's undocumented failure semantics dominate realised security, and published gate benchmarks are not validity-audited.

## Technical Approach
The evaluation is deliberately side-effect-based (did the tool actually run?) rather than log-based, so silent-drop paths cannot hide. Held-out cross-architecture harnesses validate the taxonomy predictively, and the AgentDojo trace audit shows that invalid runs silently reorder leaderboards — motivating the minimum validity record (per-run duration, error, tool traces).

## Relevance to Our Domain
Directly actionable for our agent-infrastructure hardening guidance: any tool-call gating design (MCP gateways, policy hooks in Claude Code/CodeX-style harnesses) must pin down fail-closed defaults per failure mode, and security benchmark claims should be conditioned on validity records. Pairs with the vault's SnapClaw and policy-monitor notes: least-privilege and gating mechanisms inherit the harness's failure semantics, so mechanism choice and harness choice must be co-audited.

## References
- Paper: https://arxiv.org/abs/2612.16477
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.16477 (unreachable at enrichment time)
- Related: [[how-to-snapclaw-stepwise-least-privilege-permission-flow]]

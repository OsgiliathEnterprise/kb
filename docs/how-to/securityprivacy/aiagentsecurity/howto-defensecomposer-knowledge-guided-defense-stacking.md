---
title: 'DefenseComposer: Knowledge-Guided Defense Stacking Against Indirect Prompt
  Injection'
diataxis: How-to Guide
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: DefenseComposer: Knowledge-Guided Defense Stacking Against Indirect
  Prompt (arXiv:2611.37071)'
source_url: https://arxiv.org/abs/2611.37071
date: 2026-11-30
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- how-to
---
# DefenseComposer: Knowledge-Guided Defense Stacking Against Indirect Prompt Injection

## Overview

Production LLM agent systems increasingly stack multiple defenses against indirect prompt injection (IPI) — untrusted-text inspection, tool-use restriction, output sanitization — yet each defense is designed and evaluated in isolation. DefenseComposer measures what happens when they are *composed*, identifies why improperly stacked defenses break, and distills the findings into a reusable knowledge-guided workflow for selecting and repairing defense stacks. On stacks containing previously unseen defenses, the workflow improves task completion by 15.3% over baselines under active IPI attack while holding attack success rate at 0.0%.

**Authors/venue**: Jiahe Chen, Mengdi Li, Junjie Huang, Lansheng Han, Xinfeng Li. arXiv:2611.37071, 27 Nov 2026, cs.CR/cs.AI (19 pages, 8 figures, 21 tables).

## Problem Statement

In a defense stack, **upstream defenses alter the context or tools available to downstream checks**. The practical consequence: a low attack success rate (ASR) measured on a stack can be a side effect of *broken normal execution* — the stack is so over-constraining that legitimate tasks fail alongside attacks — rather than genuine security. Evaluating defenses in isolation cannot detect this, so teams end up shipping stacks that are either insecure or unusable without knowing which.

## Method (how to evaluate and repair a defense stack)

1. **Measure composition effects**: implement 13 representative IPI defenses and evaluate **66 single- and multi-defense stacks** on **26,000+ agent trajectories**, tracking both ASR and task completion per stack.
2. **Audit failed traces**: for each underperforming stack, inspect execution traces to classify *why* it fails. The audit yields three recurring failure modes of improperly stacked defenses:
   - **Cross-defense information loss** — an upstream defense strips or rewrites content that a downstream check needs to make its decision.
   - **Incompatible execution order** — two defenses assume different positions in the pipeline; swapped, one nullifies or misfires the other.
   - **Over-broad mitigation scope** — a defense's intervention range catches legitimate operations alongside malicious ones.
3. **Repair and distill**: design targeted manual repairs for each conflict, then encode the findings as **reusable rules** driving an automated stack-selection and repair workflow (the "composer").

## Results

- The knowledge-guided workflow generalizes: on stacks containing **previously unseen defenses**, it improves task completion by **15.3%** over baselines *even under IPI attack*, with **0.0% ASR**.
- The three failure modes account for the compositional failures observed across the 66-stack evaluation, giving a practical checklist for stack audits.

## Relevance to Our Domain

This is directly actionable for anyone hardening an agent deployment: before trusting a low ASR number from your defense stack, verify that *normal* task completion didn't drop in tandem — the paper shows the two metrics move together precisely when stacking is broken. The three failure modes (information loss, execution order, mitigation scope) are a ready-made audit checklist for MCP-based agents and tool-restricted deployments, and complement our existing notes on prompt-injection defenses (CapLite, [PIPETTE purple-teaming](howto-pipette-purple-team-prompt-injection-defense.md)) by addressing the *composition* layer rather than individual defenses.

## References

- Paper: https://arxiv.org/abs/2611.37071
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.37071

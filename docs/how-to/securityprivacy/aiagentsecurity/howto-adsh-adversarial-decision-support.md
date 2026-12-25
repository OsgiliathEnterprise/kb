---
title: ADSH — Adversarial Decision Support Harness for Agent Red Teaming
diataxis: How-to Guide
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: Improving Attacks on Agents with Adversarial Decision Support (arXiv:2612.40277)'
source_url: https://arxiv.org/abs/2612.40277
date: '2026-12-25'
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- how-to
---
# ADSH — Adversarial Decision Support Harness for Agent Red Teaming

**Authors:** Roman Belaire, Ramayya Krishnan  
**Subjects:** cs.AI, cs.LG

## Overview

ADSH (Adversarial Decision Support Harness) is a reusable red-teaming abstraction for LLM agents. It structures an attack as a sequence of decisions constrained by fixed sets of adversarial tools, and it can train critics to support those decisions. The intended use is authorized evaluation of prompt-injection vulnerabilities in agent benchmarks and controlled environments.

## Problem Statement

Red-teaming a tool-using agent requires coordinating adversarial prompts with information from the environment, such as an inbox or other tool state. Open-ended generation and heuristic search depend heavily on hand-designed heuristics or tuned attacker priors, which makes systematic evaluation difficult.

## Key Contribution

- Provides a learnable abstraction for constructing prompt injections through constrained decision sequences.
- Uses fixed sets of adversarial tools to make the attack space more reusable and trainable.
- Demonstrates that trained ADSH critics can transfer the harness to other attacker LLMs and new target agents.

## Technical Approach

1. Define the attacker's allowed decisions and the fixed tool set available in the benchmark environment.
2. Use an ADSH-supported attacker or trained critic to choose the next adversarial decision.
3. Execute the resulting attack sequence in a controlled AgentDojo or MCPTox-style environment.
4. Measure attack success against the target agent and compare configurations.

This note deliberately stays at the evaluation-design level; it does not provide payload instructions or instructions for attacking systems without authorization.

## Results

- In the reported AgentDojo and MCPTox evaluations, the attack success rate of a GPT-4o attacker against large target models increased from **under 30% to over 95%** with the harness.
- After ADSH critics were trained, the harness was applied to other attacker LLMs and new target agents with similar success.

## Relevance to Our Domain

The paper is relevant to agent security because it makes prompt-injection red teaming more systematic and reproducible. For defensive work, the important lesson is to evaluate agents in isolated benchmarks and use the results to improve tool authorization, environment isolation, and detection rather than to attack unrelated systems.

## References

- Paper: https://arxiv.org/abs/2612.40277
- PDF: https://arxiv.org/pdf/2612.40277
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.40277

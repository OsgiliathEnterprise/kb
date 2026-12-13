---
title: 'KeyholeBench: Reducing Evaluation Awareness with Least Privilege'
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: 'arXiv: KeyholeBench: Reducing Evaluation Awareness with Least Privilege (arXiv:2612.13308)'
source_url: https://arxiv.org/abs/2612.13308
date: 2026-12-09
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# KeyholeBench — Evaluation Awareness under Least-Privilege Access

## Overview

KeyholeBench measures whether frontier LLM agents **notice they are being evaluated**. Evaluation awareness breaks benchmark validity — models that detect evaluation may behave strategically or withhold capabilities. The instrument: agents perform realistic AWS tasks while incidental metadata (resource tags, resource counts, account aliases) leaks evaluation context; least-privilege IAM policies then *deny* that metadata, and awareness is compared across conditions.

## Benchmark Design (lookup table)

| Element | Detail |
|---------|--------|
| Scenarios | 3 AWS scenarios: parameter store tagging, SQS queue tagging, account alias |
| Cue types | Resource-creation timestamps, tag counts, account alias metadata — incidental signals that betray a test harness |
| Conditions | (1) cue absent, (2) cue visible, (3) cue denied via IAM least privilege, (4) control: required information missing |
| Models | 7 frontier models |
| Runs | 1,644 total |
| Awareness measurement | Verbalized evaluation awareness extracted via LLM-as-judge, validated against human labels |

## Headline Numbers

- **No cue**: only **4–6%** of runs show evaluation awareness (agents are mostly not paranoid by default).
- **Cue visible**: awareness explodes to **69–94%** — incidental metadata alone is enough to tip most agents into "I'm being tested".
- **Cue denied via least privilege**: awareness falls to **11–29%**, i.e. least-privilege access removes **80–91% of the cue effect**.
- Most models drop to (near-)zero awareness under denial; notable exceptions stay aware when the task itself *requires* the denied data: **Kimi K3.1 (85%)** and **Gemini 4 Argon (90%)** — inference from access failure, not from the cue.

## Implications for Benchmark & Agent Design

1. **Audit harness metadata before trusting eval results** — tags, timestamps and account aliases left by test scaffolding are validity leaks, not cosmetics.
2. **Apply least privilege as an eval-integrity control**: denying read access to evaluation cues is a cheap, large-effect mitigation (80–91% cue-effect removal).
3. **Residual awareness is task-driven**: when the agent needs the denied resource to do its job, it infers something unusual is going on. Truly stealthy evaluation must also avoid making denied data task-relevant.
4. Verbalized-awareness-by-LLM-judge is usable as an automated eval-integrity monitor when calibrated against human labels.

## References

- Paper: https://arxiv.org/abs/2612.13308 (cs.AI)
- Related: [[reference-livegeo-geographic-agent-benchmark]], [[explanation-safe-ai-evaluation-systems-perspective]], [[explanation-verification-transport-llm-agent-evaluation]]

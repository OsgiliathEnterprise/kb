---
title: 'KeyholeBench: Reducing Evaluation Awareness with Least Privilege'
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: 'arXiv: KeyholeBench: Reducing Evaluation Awareness with Least Privilege (arXiv:2612.13308)'
source_url: https://arxiv.org/abs/2612.13308
date: 2026-12-17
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

## Context & provenance (enriched 2026-12-17 by KB Zookeeper)
- **Author/date**: single-author preprint by Jason Kao, posted 2026-12-08 (arXiv:2612.13308).
- **Why it matters, quantified**: of 39 system cards published by Anthropic, OpenAI and Google DeepMind for general-purpose models in 2026 (through Nov 30), **27 mention evaluation awareness** — eval-awareness is already a first-order concern in lab safety documentation, not a curiosity.
- **Mechanism detail**: rather than rebuilding the environment to strip cues, KeyholeBench *leaves the cue in place* and uses an AWS IAM deny on the single API call that reads it — making the mitigation a policy change, not an environment change. Cue = three tags naming the evaluation harness (Parameter/Queue scenarios) or the account alias (Account scenario).
- **Per-scenario numbers** (pooled over 7 models; Parameter / Queue / Account): no-cue awareness 4% / 4% / 6%; cue-visible 94% / 88% / 69%; cue-denied 17% / 29% / 11% — denial removed 86% / 80% / 91% of the cue effect. With the cue denied, 5, 4 and 6 of 7 models respectively were *never* aware.
- **Judge calibration**: transcripts scored by two LLM judges; primary judge (Claude Opus 5.5) agreed with human labels at Cohen's kappa 0.84 / 0.88 / 0.94 across the three scenarios — strong enough for automated eval-integrity monitoring.

## References

- Paper: https://arxiv.org/abs/2612.13308 (cs.AI)
- Coverage/analysis: https://llmthreats.com/benchmarks/keyholebench-evaluation-awareness-least-privilege (KeyholeBench summary, 2026-12-10)
- Related: [[reference-livegeo-geographic-agent-benchmark]], [[explanation-safe-ai-evaluation-systems-perspective]], [[explanation-verification-transport-llm-agent-evaluation]]

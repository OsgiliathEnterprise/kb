---
title: 'When AI Agents Fall Short: Evaluating Computer-Use Agents for Nonvisual Interaction'
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: 'arXiv: When AI Agents Fall Short: Evaluating Computer-Use Agents for Nonvisual
  Interaction (arXiv:2612.07780)'
source_url: https://arxiv.org/abs/2612.07780
date: 2026-12-09
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# When AI Agents Fall Short: Evaluating Computer-Use Agents for Nonvisual Interaction

## Overview
Existing computer-use-agent (CUA) evaluations rely on predefined benchmark tasks and end-to-end success metrics, offering little insight into everyday use — and almost never consider accessibility. This paper runs a human-centered evaluation with real blind screen-reader users, on their own self-issued commands, to measure how well CUAs support nonvisual interaction.

## Evaluation Protocol (lookup specs)
| Dimension | Specification |
|---|---|
| Grounding data | Three-week, IRB-approved **diary study** with **8 blind screen-reader users** on everyday **Windows** desktop activities |
| Instrument | **OLLA**, a screen-reader-accessible CUA prototype (powered by **GPT-5** during the study) |
| Command corpus | **1,258 participant-issued commands** across **12 desktop applications** = **304 normalized task intents** |
| Systems evaluated | **5 CUAs** — OLLA/GPT-5 plus replays of Claude Sonnet Computer Use, Gemini 2.5 Computer Use, UI-TARS, Qwen3-VL; shared system prompt/interface observations/action schema, fresh app instance per command |
| Metrics | Task outcomes, **step-level progress**, execution traces + interviews; 4 annotators built reference steps (Krippendorff's α = 0.84) |
| Per-interaction data | User command, screenshots, UI trees, model responses, generated actions, execution histories |

## Key Measurements
| CUA | Full-command success | Mean step progress (partial attempts) |
|---|---|---|
| GPT-5 (best) | **52.5%** | **68.3%** |
| Claude Sonnet CU | 48.5% | 65.6% |
| Gemini 2.5 CU | 43.9% | 60.6% |
| UI-TARS | 39.8% | 56.2% |
| Qwen3-VL | 37.9% | 53.0% |

GPT-5 vs Claude Sonnet difference not statistically significant (p = .071). Across all models, 33.3–34.9% of attempts were *partial completions* — substantial intermediate progress that end-to-end success metrics hide entirely.

## Failure Taxonomy
Across **3,489 unsuccessful executions**: 22.6% **ungrounded actions**, 20.7% **failure to discover hidden interface paths** (interface grounding). Among **2,148 partially completed executions**: 22.4% **lost user constraints** (constraint tracking), 19.1% **termination-recognition failures** (task termination). Categories are nonexclusive. Participants additionally emphasized wanting **contextual explanations, situated assistance/troubleshooting, workflow learning, and control over consequential actions** — dimensions end-to-end success metrics do not capture at all.

## Interpretation
A CUA that passes sighted GUI benchmarks (OSWorld, WebArena, VisualWebArena-style) completes barely half of real commands issued by blind users — accessibility workflows act as a robustness probe that exposes grounding, state-tracking, and termination weaknesses common to any non-canonical interface (TUIs, headless systems, assistive-mediated layers). The authors motivate human-centered, accessibility-aware evaluation measuring reliability and usefulness, not just task completion.

## Provenance
This paper condenses the authors' **EMNLP 2026 main-conference paper** "Are we there yet? Assessing computer-use agents for blind users' accessible interaction with desktop applications" (arXiv:2609.00524, same group) — task distribution, performance, taxonomy, and interview figures are reproduced from it. Related: A11y-CUA dataset (CHI 2026) first characterized the accessibility gap in CUAs.

## Relevance to Our Domain
Reference-grade protocol and numbers for the agent-evaluation track: participant-generated commands + step-level progress + execution traces is a reusable evaluation design that catches failure modes predefined benchmarks hide.

## References
- Paper: https://arxiv.org/abs/2612.07780 (v1, 4 Dec 2026; CC BY 4.0)
- Authors: Satwik Ram Kodandaram, Monalika Padma Reddy, Xiaojun Bi, Jiawei Zhou, IV Ramakrishnan, Vikas Ashok (Stony Brook University; corresponding: skodandaram@cs.stonybrook.edu)
- arXiv: 2612.07780 [cs.AI, cs.CL, cs.HC]
- Venue: Agent Evaluation Science Symposium, Fall 2026, NYC (https://evalscience.org/2026fall-nyc/)
- Prior version: arXiv:2609.00524 (EMNLP 2026 main)

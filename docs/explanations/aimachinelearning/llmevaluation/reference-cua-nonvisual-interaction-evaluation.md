---
title: 'When AI Agents Fall Short: Evaluating Computer-Use Agents for Nonvisual Interaction'
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: arXiv
source_url: https://arxiv.org/abs/2612.07780
date: '2026-12-08'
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
| Grounding data | Three-week **diary study** with **8 blind screen-reader users** |
| Instrument | **OLLA**, a screen-reader-accessible CUA prototype |
| Command corpus | **1,258 participant-issued commands** across **12 desktop applications** |
| Systems evaluated | **5 CUAs** on the participant-generated commands |
| Metrics | Task outcomes, **step-level progress**, execution traces + interviews |

## Key Measurements
| Measure | Result |
|---|---|
| Best-performing agent, full command completion | **52.5%** |
| Best agent, partially completed attempts | **68.3%** of required steps on average |

## Failure Taxonomy
Failures concentrate in three capability gaps: **interface grounding** (finding the right control through the accessibility tree), **constraint tracking** (holding task requirements across steps), and **task termination** (knowing when to stop). Participants additionally emphasized wanting **contextual explanations, situated assistance, and control over agent actions** — dimensions end-to-end success metrics do not capture at all.

## Interpretation
A CUA that passes sighted GUI benchmarks completes barely half of real commands issued by blind users — accessibility workflows act as a robustness probe that exposes grounding, state-tracking, and termination weaknesses common to any non-canonical interface (TUIs, headless systems, assistive-mediated layers). The authors motivate human-centered, accessibility-aware evaluation measuring reliability and usefulness, not just task completion.

## Relevance to Our Domain
Reference-grade protocol and numbers for the agent-evaluation track: participant-generated commands + step-level progress + execution traces is a reusable evaluation design that catches failure modes predefined benchmarks hide.

## References
- Paper: https://arxiv.org/abs/2612.07780
- Authors: Satwik Ram Kodandaram, Monalika Padma Reddy, Xiaojun Bi, Jiawei Zhou, IV Ramakrishnan, Vikas Ashok
- arXiv: 2612.07780 [cs.AI, cs.CL, cs.HC], submitted 4 Dec 2026
- Venue: Agent Evaluation Science Symposium, Fall 2026, NYC (https://evalscience.org/2026fall-nyc/)

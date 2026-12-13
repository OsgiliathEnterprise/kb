---
title: Monitoring Activations for Real-Time Detection of Cyber Misuse
diataxis: How-to Guide
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: Monitoring Activations for Real-Time Detection of Cyber Misuse (arXiv:2611.37857)'
source_url: https://arxiv.org/abs/2611.37857
date: 2026-12-01
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- how-to
---
# Monitoring Activations for Real-Time Detection of Cyber Misuse

## Overview

A practical recipe for detecting harmful *cyber* misuse of a deployed LLM in real time, without the cost of running a second LLM judge on every step. The paper introduces **Iris Cyber Probe (ICP)**: a small recurrent classifier that reads the deployed model's internal activations at every token and flags chunks where the user is attempting malicious use or the model is providing harmful assistance. It ships with working integrations into vLLM and SGLang, with measured end-to-end overhead of under 1% throughput loss.

## Problem Statement

An LLM that helps a defender secure a system can equally help an attacker compromise it. The standard mitigation — a second LLM checking each step of an agentic interaction — adds significant inference cost and latency, which makes continuous monitoring impractical at production scale. What's missing is a cheap detector that watches the model *while it runs* rather than re-reading its text output.

## Key Contribution

- **ICP architecture**: a small recurrent classifier operating on token-level activations of the deployed model (trained on top of Beam-501B-A23B), covering both sides of the interaction: harmful user requests and harmful model assistance.
- **Training data at scale**: over one million labeled chunks of agentic traces from automated red teaming plus vendor-sourced traces, with labels distinguishing harmful request vs. harmful assistance.
- **Production integration**: ICP wired into vLLM and SGLang serving stacks.
- **Measured cost**: with SGLang, only a 0.6% reduction in output throughput at 64 concurrent users when the probe runs on one additional GPU.

## Technical Approach (deployment steps)

1. **Train the probe** — collect agentic traces (red-team + production), label chunks for harmful user intent and harmful model output; train a small recurrent classifier over the target model's per-token activations.
2. **Calibrate the operating point** — tune the flagging threshold against benign validation traffic; the paper calibrates to flag at most 5% of benign traces.
3. **Integrate into the serving engine** — hook the probe into vLLM or SGLang so it reads activations as tokens are generated; run the probe on a separate GPU so inference is not serialized behind detection.
4. **Operate** — flag chunks in real time; because the probe sees both user-request and model-assistance signals, it can distinguish "user asking for harm" from "model complying with harm."

## Results

- ICP detects **93.1%** of harmful test chunks vs **72.7%** for a Kimi K3 text-based monitor, at the same calibration point (≤5% benign flag rate).
- Overhead: 0.6% output-throughput reduction with SGLang at 64 concurrent users, probe on one extra GPU — i.e., near-free compared to a second-LLM judge per step.

## Relevance to Our Domain

- Directly complements our agent-security monitoring notes (GateWatch boolean-circuit monitors, certified execution harnesses): activation-level probing is the "inside the model" tier of a layered defense.
- The vLLM/SGLang integration pattern is reusable for any deployment that needs runtime misuse detection on shared infrastructure — pairs well with multi-tenant isolation topics in our LLM-serving coverage.
- The calibration protocol (fixed benign flag-rate budget) is a transferable method for tuning any runtime safety monitor.

## References

- Paper: https://arxiv.org/abs/2611.37857
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.37857

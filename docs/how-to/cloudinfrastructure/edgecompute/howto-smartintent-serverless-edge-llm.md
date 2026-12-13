---
title: 'SmartIntent: A Serverless Edge Intelligence Architecture with Local LLMs for
  Building Automation'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: edge-compute
source: 'arXiv: SmartIntent: A Serverless Edge Intelligence Architecture with Local
  LLMs for (arXiv:2611.38743)'
source_url: https://arxiv.org/abs/2611.38743
date: 2026-12-02
keywords:
- knowledge-base
- edge-compute
- cloud-infrastructure
- how-to
---
# SmartIntent: A Serverless Edge Intelligence Architecture with Local LLMs for Building Automation

## Overview
SmartIntent (Zhenghao Wu et al., submitted 2026-11-28) is a **serverless edge-intelligence architecture** that runs local LLMs to interpret ambiguous, multilingual, context-dependent requests in building automation — with deterministic validation before anything reaches a physical device. The paper contributes both the architecture and a full evaluation of LoRA-adapted compact models (Qwen3.5-4B) against larger local models and remote API baselines, measured on quality, latency, *and* energy in a real K3s/Knative deployment.

## Problem Statement
Building-automation edge systems must handle natural-language requests that are ambiguous, multilingual, and context-dependent (which room? which device state?), and — critically — the structured output must be **checked before device dispatch**. Sending an unvalidated LLM output to HVAC or lighting actuators is unacceptable, and remote API calls add latency, cost, and a privacy boundary that edge deployments often can't cross.

## The Architecture (components)
1. **Local LLM intent services** — compact models adapted with LoRA, running on the edge node.
2. **Device-state aggregation** — current device states are gathered as context for interpretation.
3. **Context-grounded JSON interface** — the model must emit structured intent JSON grounded in the actual device context (not free text).
4. **Deterministic pre-dispatch checks** — a rule-based validation layer that rejects/repairs invalid outputs before orchestration.
5. **Orchestration + device microservices** — serverless execution of the validated actions.

## How to Reproduce the Evaluation
- Build a **2,000-instance Chinese-English-French test set** covering ambiguous/context-dependent requests.
- Adapt two compact LLMs with **LoRA**; compare against compact/medium/large local models and remote API baselines.
- Keep two metric families separate:
  - **Offline structured-intent metrics**: clarification handling, device identification, action-parameter correctness.
  - **Deployment-level metrics**: valid-output rate, latency, energy per run (measured on the actual K3s/Knative cluster).

## Results
- **Qwen3.5-4B + LoRA** beats its base model by **+22.8 pp** (clarification handling), **+20.9 pp** (device identification), **+13.1 pp** (action-parameter correctness).
- It matches or exceeds **Qwen3.6-27B** on format compliance and clarification handling, staying only 1.0–1.9 pp below it on device/action-parameter correctness — a 4B model nearly closing the gap to a ~7× larger one via task-specific adaptation.
- In the local **K3s/Knative deployment**: valid-output rate **+10.0–14.9 pp** over base, baseline-adjusted run-level energy **−5.2–18.4%**, latency **+10.9–16.6%**.
- **Thinking mode trade-off**: adds at most +1.6 pp output validity but costs **+58.2–118.2% latency** and **+78.5–152.2% energy** — not worth it for this latency-sensitive, execution-oriented use case.

## Relevance to Our Domain
A concrete, measured recipe for the "local LLM at the edge" pattern: serverless (Knative on K3s) + LoRA-adapted compact model + deterministic output validation as the safety gate before actuation. The explicit validity/latency/energy trade-off numbers — especially the thinking-mode penalty — are directly useful for sizing edge inference deployments and deciding when a 4B local model is sufficient versus a remote API call. Complements the Netlify edge-functions/Firecracker note in this topic with the LLM-serving side of edge compute.

## References
- Paper: https://arxiv.org/abs/2611.38743
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.38743

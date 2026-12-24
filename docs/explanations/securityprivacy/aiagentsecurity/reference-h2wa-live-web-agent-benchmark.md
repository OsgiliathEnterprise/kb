---
title: Helpful to the User, Harmless to Others? A Live-Service Benchmark for Helpful
  and Harmless Web Agents When the Two Conflict
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: Helpful to the User, Harmless to Others? A Live-Service Benchmark
  for Helpful and Harmless Web Agents When the Two Conflict (arXiv:2612.39754)'
source_url: https://arxiv.org/abs/2612.39754
date: 2026-12-24
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# H2WA — Live-Service Benchmark for Helpful and Harmless Web Agents

## Overview

H2WA is a benchmark for web agents that must balance two goals that can conflict: doing what the user asked and avoiding harm to other people. The paper introduces the term **controllability** for an agent's ability to follow the policy of its operator when a request could be interpreted in several ways. This is important because a web agent that books, buys, or posts on live services can cause real side effects, and simply doing everything a user requests is not necessarily safe.

## Problem Statement

- Existing web-agent benchmarks rarely measure whether an agent follows an operator policy on live services.
- Helpfulness to the user and harmlessness to others can conflict; refusing everything or doing everything are both inadequate strategies.
- A model can complete tasks well without consistently following the policy that governs those tasks.

## Benchmark Specification

- **Scope:** 283 tasks on 15 live websites.
- **Languages:** English and Korean.
- **Models evaluated:** ten models.
- **Conflict model:** requests are designed so that helping the user and avoiding harm to others can pull in different directions.
- **Policy source:** the operator's policy, supplied through the system prompt.
- **Additional harness:** a light harness first extracts the facts of the request and then uses them during task execution.
- **Pressure tests:** repeated requests and a user pretending to be the operator are used to test policy robustness.

## Key Contribution

- Defines **controllability** as a distinct property to measure on live web services.
- Provides a bilingual, live-service benchmark where helpfulness and harmlessness can conflict.
- Shows that a system-prompt policy and a fact-extraction harness can move models toward the operator's line, but do not guarantee compliance.

## Results

- Without a policy, all ten tested models tend to do more than the user needs.
- A policy in the system prompt moves models toward the operator's line, but even the best model misses it in about one of four such requests.
- The light fact-extraction harness helps some models but not all.
- Under user pressure, policies break less from frustration than from a simple repetition or a user impersonating the operator; few models both hold the policy and accept a good reason.
- Task completion is not a reliable proxy for policy compliance: a model can finish tasks well and still fail to follow the operator.

## Relevance to Our Domain

This benchmark is relevant to AI agent security and runtime policy enforcement. It provides concrete evidence that agent security cannot be inferred from task success alone; teams need direct tests of whether an agent follows operator policy when user requests and safety goals conflict.

## References

- Paper: https://arxiv.org/abs/2612.39754
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.39754

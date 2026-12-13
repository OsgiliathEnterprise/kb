---
title: 'Cancellation Is Not Reclamation: Cleanup Ownership and Resource Accounting
  in Software-Agent Evaluation'
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: 'arXiv: Cancellation Is Not Reclamation: Cleanup Ownership and Resource Accounting
  (arXiv:2612.04803)'
source_url: https://arxiv.org/abs/2612.04803
date: 2026-12-04
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# Cancellation Is Not Reclamation: Cleanup Ownership and Resource Accounting in Software-Agent Evaluation

## Overview

This paper (cs.SE, accepted to the AgenticSE workshop at AAAI 2027) tackles a subtle but expensive gap in how software-agent evaluations are run: when an agent's execution is cancelled or interrupted, *who* is responsible for releasing the underlying resources — and does anyone actually do it? The authors compare 15 execution components across eight measurement cases using an operation-level contract record that ties observed events and resource boundaries to concrete engineering decisions. Their controlled Docker study (on OpenSandbox) independently reproduces and extends earlier reports of "cancellation retention": cancelling a container after the backend accepted the create request but before the container ID was delivered to the caller leaves the container running for well over 30 seconds, while every properly-destroyed control vanished immediately.

## Problem Statement

Software-agent evaluation harnesses depend on execution environments that (a) preserve task state, (b) release resources after interruption, and (c) expose interpretable costs. In practice these three properties are entangled: cancellation paths, lifetime policies (finite vs. manual), and resource accounting each behave differently depending on *where* in the create/destroy lifecycle a failure or cancellation lands. If harness authors assume "cancelled = cleaned up", their cost measurements and even their validity claims can be silently wrong — orphaned containers keep consuming capacity while the benchmark believes the trial ended.

## Key Contribution

- An operation-level contract record that connects observed events (create, acceptance, ID delivery, destroy, expiry) to resource boundaries, making cleanup ownership explicit per execution component.
- A controlled reproduction of cancellation retention: in 18 main trials, all 12 normal-destroy and known-ID controls issued SDK deletion and showed container absence at the first post-return check; **all six** creates cancelled after backend acceptance but before ID delivery retained containers beyond 30 seconds.
- Characterization of lifetime policies: finite-lifetime targets were reclaimed by expiry (a separate default-lifetime check measured expiry reclamation around 600 s), while manual-lifetime targets required administrative removal after observation.
- A distinction between *acquisition speed* and *full-cycle speedup*: faster container acquisition can come with greater reserved capacity, so rollout speedup does not equal full-cycle speedup.
- A six-field checklist connecting the findings to evaluation validity, task success, lifecycle events, and resource accounting for agent harnesses.

## Technical Approach

The study is comparative rather than architectural: each of the 15 execution components is exercised under the same eight measurement cases, and every event is logged against the contract record so that ownership of cleanup can be attributed (SDK caller, backend, lifetime policy, or administrator). The OpenSandbox Docker experiments isolate the race window between backend acceptance and ID delivery — the moment where a cancellation has no handle to destroy with — and then verify actual container absence at the first check after return, rather than trusting API responses.

## Results

- Cancellation before ID delivery: 6/6 trials retained containers beyond 30 s; normal destroy paths: 12/12 controls absent at first post-return check.
- Default-lifetime expiry reclamation measured around 600 s in the dedicated check.
- Faster acquisition correlated with greater reserved capacity — a direct warning against reading "faster start" as "cheaper trial".

## Relevance to Our Domain

Agent evaluation and agent harnesses are a core topic of this KB (see the many notes on coding-agent evaluation, sandboxes, and cost). This paper gives evaluators a concrete failure mode to check for — orphaned execution environments after cancellation — plus a reusable checklist. For anyone building or auditing an agent-eval pipeline: verify cleanup ownership at the ID-delivery boundary, measure full-cycle (not just rollout) speedup, and treat reserved capacity as part of the cost model.

## References

- Paper: https://arxiv.org/abs/2612.04803
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.04803
- Authors: You Liu, Quanchao Lu

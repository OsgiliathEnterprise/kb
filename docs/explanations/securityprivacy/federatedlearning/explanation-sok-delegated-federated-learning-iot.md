---
title: 'SoK: When FL Clients Cannot Train -- Delegated Federated Learning for IoT'
diataxis: Explanation
domain: security-privacy
topic: federated-learning
source: 'arXiv: SoK: When FL Clients Cannot Train -- Delegated Federated Learning
  for IoT (arXiv:2611.34876)'
source_url: https://arxiv.org/abs/2611.34876
date: 2026-11-28
keywords:
- knowledge-base
- federated-learning
- security-privacy
- explanations
---
# SoK: Delegated Federated Learning for IoT

## Overview
This systematisation-of-knowledge paper names and dissects a setting that practical IoT deployments force on federated learning: when clients physically cannot train, training is **delegated** to more capable parties. The authors formalise "Delegated FL" as the separation of data ownership from execution of owner-attributed learning, audit 29 existing systems, and show that individually sound security mechanisms routinely fail to compose into the same end-to-end guarantee.

## Problem Statement
Classic FL assumes each client can compute its own update. Tiny IoT devices break that assumption, so designs offload some or all client-side training to gateways, edge servers, or the server itself. Once execution is delegated, three things must hold simultaneously — the delegate's view must stay private, the owner must be able to attribute what was actually computed on their data, and the residual workload must still fit the owner's hardware — but literature mechanisms are validated one at a time.

## Key Contributions
- A framework for Delegated FL along three dimensions evaluated over the *same delegated transition*: **delegate-view privacy**, **delegated attribution**, and **constrained-owner feasibility**.
- An audit of 29 systems revealing a recurring **composition gap**: privacy mechanisms protect selected artifacts without characterising the delegate's accumulated view; attribution mechanisms bind individual execution relations without binding the complete delegated transition; offloading papers never verify the owner's residual resource budget.
- Controlled Raspberry Pi studies demonstrating the gaps concretely:
  - encrypted inputs can still leak through an exposed residual;
  - locally "retained" labels remain inferable from split-learning gradients;
  - message authentication can reject tampering yet fail to prove the executor performed the prescribed computation.

## Technical Approach
The SoK positions each of the 29 systems on the three-dimensional framework, then runs targeted experiments on real constrained hardware to test whether per-component guarantees survive composition. The label-inference and residual-leakage studies attack split-learning's core claims; the attribution study distinguishes authenticity (who sent this) from integrity-of-execution (was this the prescribed computation).

## Results
No audited system establishes privacy, attribution, and residual owner cost jointly over the same delegated transition; the Pi experiments confirm each gap is exploitable rather than hypothetical.

## Relevance to Our Domain
As federated and edge learning move into IoT/edge fleets, "the client trains" is fiction — someone else trains on the owner's data. This note is the reference framing for evaluating any delegated/split-learning vendor: demand guarantees over the whole transition, not per-artifact claims. Pairs with the vault's existing FL privacy note on exact training-data recovery from gradients.

## References
- Paper: https://arxiv.org/abs/2611.34876
- Related in vault: [[explanation-stealing-exact-training-data-from-federated-gradients-with-sam]] (security-privacy/llm-privacy)

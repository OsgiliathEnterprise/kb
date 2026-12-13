---
title: 'FireAnt: Efficient on-device agentic phone control'
diataxis: How-to Guide
domain: ai-infrastructure
topic: agent-infrastructure
source: 'arXiv: FireAnt: Efficient on-device agentic phone control (arXiv:2612.06285)'
source_url: https://arxiv.org/abs/2612.06285
date: 2026-12-05
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- how-to
---
# FireAnt: Efficient on-device agentic phone control

## Overview
FireAnt is an **API-first framework for agentic phone control** built around a design principle that inverts the usual approach: efficiency is not a property of the agent alone but an **end-to-end property of the environment *and* the agent together**, so it should be designed jointly. Most prior work on autonomous phone control shrinks or speeds up the policy while leaving the environment untouched — a real, GUI-first app driven through screenshots and a vision-language backbone, where the strongest agents are large VLMs. FireAnt instead mocks target applications as lightweight FastAPI servers, lets the agent plan and act only over structured APIs (never pixels), and uses a portable action layer to deploy the same trained policy to real on-device apps without retraining.

## Problem Statement
The dominant paradigm for phone agents treats the environment as fixed: a real GUI-first application, operated via screenshots + a vision-language model. Under that interface the best-performing agents are large VLMs — which is exactly what makes them hard to run *on device* under memory and latency constraints. Efficiency efforts typically start from a vision-language model (LVM) as the given starting point rather than asking whether the whole system (environment + agent) can be made efficient by design. FireAnt challenges that framing: if you can change the environment's interface, you can make the agent cheap *by construction*.

## Key Contribution
- **API-first environment**: target applications are mocked as lightweight **FastAPI servers** rather than full GUI stacks — a cheap, scalable substrate for data generation and training.
- **Structured action space**: the agent plans and acts only over these structured APIs, never over pixels, removing the vision backbone from the hot path.
- **Portable Action Layer**: reconciles interface differences between the mocked training-time environment and the real on-device target, so a single trained policy deploys to either without retraining.
- **Flexible harness**: supports context management and safety controls for on-device deployment.

## Technical Approach
The framework co-designs two halves. On the environment side, applications are replaced by FastAPI mocks that expose the same capabilities through structured endpoints — this is what makes large-scale data generation and training cheap (no screenshot capture, no pixel rendering). On the agent side, the policy operates over API calls rather than GUI coordinates, so a much smaller model suffices. The portable action layer is the bridge: it translates between the mock's interface and the real app's interface at deployment time, decoupling "where the policy was trained" from "where it runs." This separation is what lets an on-device-scale model retain frontier-agent-level task success.

## Results
- Trained with the mock environments + portable action layer, the resulting policy **Pareto-dominates GUI-grounded and frontier general-purpose baselines** in the trade-off between **success rate and efficiency** on both **MobileWorld** and **MobileGym++**.
- Enables efficient control of real phone applications under the memory/latency constraints of on-device deployment.

## Relevance to Our Domain
A useful design-principle note for the KB's **agent infrastructure** coverage, especially the mobile-agent thread (the KB already has notes on mobile GUI agents and cross-platform mobile automation). The transferable idea is *interface-level co-design*: replacing a pixel/GUI interface with a structured API interface is what makes small on-device policies competitive with large VLM-based agents. That reframes "efficient agent" from "smaller model" to "cheaper environment + right action space," which generalizes beyond phones to any tool-use agent where the environment's interface can be influenced.

## References
- Paper: https://arxiv.org/abs/2612.06285 (v1, submitted 2026-12-03; primary cs.AI)
- Authors: Amir Jalalirad, Tribhuvanesh Orekondy, Aleix Torres-Camps, Alex Batlle Casellas, et al. (16 authors; verified vs arXiv API 2026-12-05)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.06285

## Status (verified 2026-12-05)
Title and abstract verified against the arXiv API metadata fetched 2026-12-05. Content derived from the published abstract; no new empirical claims introduced beyond what the paper states.

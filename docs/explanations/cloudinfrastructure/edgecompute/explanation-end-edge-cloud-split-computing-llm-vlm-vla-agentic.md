---
title: 'End-Edge-Cloud Split Computing for LLMs, VLMs, VLAs, and Agentic AI: Systems,
  Orchestration, Challenges, and Emerging Directions'
diataxis: Explanation
domain: cloud-infrastructure
topic: edge-compute
source: 'arXiv: End-Edge-Cloud Split Computing for LLMs, VLMs, VLAs, and Agentic AI:
  Systems, (arXiv:2612.10434)'
source_url: https://arxiv.org/abs/2612.10434
date: 2026-12-09
keywords:
- knowledge-base
- edge-compute
- cloud-infrastructure
- explanations
---
# End-Edge-Cloud Split Computing for LLMs, VLMs, VLAs, and Agentic AI

## Overview
A 45-page systems survey (16 authors) that reframes classic *split computing* — partitioning neural network layers across end, edge, and cloud devices — for the foundation-model era. The central observation: once the workload is an LLM, VLM, vision-language-action (VLA) model, or agentic pipeline, "where to cut the network" is no longer the only question. Partitioning decisions now interlock with perception, reasoning, memory, planning, verification, and action execution, and must be co-decided with runtime orchestration.

## Problem Statement
Conventional split computing distributed computation only; foundation-model-based systems on the end-edge-cloud continuum distribute *cognition functions* too. This creates new interdependencies among model architecture, compute resources, communication conditions, and application requirements, with no unified framework for reasoning about model partitioning, functional decomposition, and runtime orchestration jointly.

## Key Contribution
- A **unified taxonomy** of end-edge-cloud split covering LLM, VLM, VLA, and agentic systems, with their architectural and runtime mechanisms.
- A structured **trade-off analysis** across five axes: computational placement, information representation, state management, communication, and execution coordination — and how these trade-offs shift from language generation → multimodal understanding → agentic reasoning → closed-loop embodied execution.
- Identification of five open research fronts: adaptive decomposition & reasoning; semantic communication & distributed state; temporally consistent embodied execution; cross-layer co-design & resilient orchestration; application-centric evaluation.

## Technical Approach
Comparative survey methodology: classify systems by how they decompose model + function + state across the continuum, then analyze how the decomposition interacts with communication and real-time constraints. The embodied (VLA/robotics) case is treated as the hardest regime because closed-loop action execution imposes temporal consistency requirements that pure inference does not.

## Results
No single-system benchmark (it is a survey). Its value is the taxonomy and the mapping of which design axes dominate at each stage of the inference → generation → agentic → embodied progression; framed as a shift from "distributed model inference" toward "adaptive hierarchical intelligence."

## Relevance to Our Domain
The reference map for any edge/on-device inference architecture we design: it tells us which decisions (partition point, state location, semantic vs raw communication, orchestration policy) must be made *together*, and which failure modes (state inconsistency, temporally incoherent embodied action, fragile orchestration) to design against. Surveys of this breadth mark edge-native agentic systems as an actively consolidating field worth deeper KB coverage.

## References
- Paper: https://arxiv.org/abs/2612.10434 (published 2026-12-07; 45 pages, 5 figures, 8 tables)
- Lead authors: Rajat Bhattacharjya, Mike Heddes, Sing-Yao Wu et al.; senior: Nalini Venkatasubramanian, Marco Levorato, Nikil Dutt
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.10434

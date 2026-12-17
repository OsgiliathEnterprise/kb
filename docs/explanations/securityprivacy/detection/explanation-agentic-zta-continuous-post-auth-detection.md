---
title: Multi-Agent Zero Trust Framework for Cyber Attacks Detection and Mitigation
diataxis: Explanation
domain: security-privacy
topic: detection
source: 'arXiv: Multi-Agent Zero Trust Framework for Cyber Attacks Detection and Mitigation
  (arXiv:2612.25038)'
source_url: https://arxiv.org/abs/2612.25038
date: 2026-12-17
keywords:
- knowledge-base
- detection
- security-privacy
- explanations
---
# Agentic-ZTA — Continuous Post-Authentication Detection with a RAG-Grounded Agent Mesh

## Overview
Zero Trust Architecture says trust must be continuously re-evaluated, yet most deployed access-control stacks verify only at initial authorization — sessions go stale and unprotected afterwards. This paper (IEEE BigData 2026) extends the authors' Agentic-ZTA framework with a **RAG-grounded multi-agent architecture**: a central Policy Engine agent orchestrates specialized LLM agents that keep watching live session telemetry and can autonomously trigger containment.

## Problem Statement
Post-authentication attacks are the blind spot of session-time trust: device posture drift, credential cloning, insider command injection, and sensor telemetry fabrication all happen *after* a legitimate login. Rule-based session monitoring either misses these or floods analysts with false positives.

## Key Contribution
- A Policy Engine (PE) agent that orchestrates core and supporting LLM agents for continuous monitoring of live session telemetry.
- Agents retrieve security policies, system logs, and cyber threat intelligence via **RAG**, grounding decisions in the operator's actual policy corpus rather than model priors alone.
- Risk assessments from multiple agents are fused through a **confidence-weighted trust algorithm**; high-confidence verdicts trigger automated containment actions.
- Evaluation on a five-zone Internet of Battlefield Things (IoBT) coalition testbed against four MITRE ATT&CK-mapped post-authentication scenarios (602 samples).

## Technical Approach
The architecture separates roles: core agents specialize in telemetry analysis streams, supporting agents supply policy retrieval and CTI enrichment. The PE fuses per-agent risk assessments with confidence weighting into a trust score per session; drift below threshold → containment (session kill, re-auth challenge). Because every retrieval and fusion step is logged against a policy reference, decisions are auditable — a design goal the authors stress for coalition environments where attribution matters.

## Results
On 602 evaluation samples: **95.7% detection accuracy, 94.9% precision, 97.7% recall, 96.2% F1, 6.9% FPR** across the four post-authentication scenarios.

## Relevance to Our Domain
The paper is a concrete blueprint for the "continuous authorization" gap that shows up repeatedly in our agent-infrastructure coverage: once a session or an agent identity is granted, nothing keeps re-checking it. The confidence-weighted fusion of multiple agent verdicts over RAG-retrieved policy is directly transferable to production agent platforms (compare the AI agent identity patterns and Aegis zero-trust notes). The IoBT setting is exotic, but the five-zone testbed maps neatly onto any segmented enterprise network.

## References
- Paper: https://arxiv.org/abs/2612.25038
- Prior framework: Agentic-ZTA, arXiv:2610.05782
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.25038
- Related: explanation-ai-agent-identity-patterns-production, explanation-aegis-zero-trust-hpc-ai-agents

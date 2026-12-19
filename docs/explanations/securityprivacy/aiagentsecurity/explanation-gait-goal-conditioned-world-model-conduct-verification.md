---
title: 'GAIT: Verifying AI Agents'''' Conduct Against Their Declared Intent with Goal-Conditioned'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: GAIT: Verifying AI Agents'''' Conduct Against Their Declared Intent
  with Goal-Conditioned (arXiv:2612.14080)'
source_url: https://arxiv.org/abs/2612.14080
date: 2026-12-10
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# GAIT: Verifying AI Agents' Conduct Against Their Declared Intent with Goal-Conditioned World Models and Anytime-Valid Tests

## Overview
GAIT (Daniele Comi, sole author; arXiv 2612.14080, cs.CR, submitted 2026-12-08, 14 pp; code/models/benchmarks at github.com/comidan/agent-gait) tackles a subtle agent-security failure: an agent hijacked by prompt injection, a compromised tool, or misalignment can pursue an undeclared objective while **every individual action stays within permission**. Permission checks pass; conduct diverges from the declared mandate. GAIT audits conduct against declaration using a learned goal-conditioned world model plus statistically rigorous, anytime-valid testing.

## Problem Statement
Existing agent guardrails check per-action authorization but cannot detect "legal" action sequences that serve an unannounced goal. Detection needs (1) a predictive model of what the agent *would* do under each candidate objective, and (2) a sequential test with false-alarm guarantees even when monitoring runs for an entire session.

## Key Contribution
- A **goal-conditioned world model**, trained self-supervised on honest traffic in a joint-embedding predictive architecture (JEPA), yielding a predictive density over the agent's next move under any objective.
- **Inverse planning over candidate objectives**: each observed move is scored under the declared mandate and under alternatives; likelihood ratios accumulate in an **anytime-valid e-process**, bounding false-alarm probability over the whole session via Ville's inequality.
- **Null profiling of private preferences**: undeclared-but-benign preferences are modeled under the null, so mere concealment does not register as deception — only conduct better explained by a disallowed objective does.
- Enforcement hook: crossing the evidence threshold blocks the next action and names the objective that best explains the conduct.

## Results
On simulated tool-using agents: 0.3% false alarms while catching 71% of misuse carried out through permitted calls, 100% of unrequested changes, 94% of misuse on unseen task types (task-specific detectors miss these or bust their false-alarm budget). Mid-session hijacks remain weakest (43%). In simulated negotiation, GAIT lands within 1.4 points of a supervised lie classifier without ever seeing labelled lies, and generalizes to unseen lie types. Code, models and benchmarks released.

## Relevance to Our Domain
Directly extends our agent-audit line (AuditWild, PRISM, AgentFlow, Traceability as Control): GAIT is among the first runtime-conduct monitors with **formal sequential statistical guarantees** rather than post-hoc heuristics. The e-process/Ville construction is a reusable pattern for any long-running agent monitor needing session-wide false-positive bounds — relevant to our AIPVE-style runtime governance notes.

## References
- Paper: https://arxiv.org/abs/2612.14080
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.14080
- Related in vault: `explanation-auditwild-heterogeneous-agent-behavior-monitoring.md`, `explanation-agentflow-forensic-tracing-orchestration.md`, `explanation-traceability-as-control.md`

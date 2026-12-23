---
title: Provenance-Grounded Runtime Enforcement for Agentic SOC Assistants
diataxis: How-to Guide
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: Provenance-Grounded Runtime Enforcement for Agentic SOC Assistants
  (arXiv:2612.34533)'
source_url: https://arxiv.org/abs/2612.34533
date: '2026-12-23'
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- how-to
---
# Provenance-Grounded Runtime Enforcement for Agentic SOC Assistants

**Authors:** Georgios Koutidis and five co-authors

## Overview

Security-operations assistants can triage alerts and invoke response tools such as host isolation. Logs and threat-intelligence reports may contain attacker-written instructions, so a prompt injection can make the assistant call a permitted tool with an incorrect target. Checking only the tool schema cannot detect that problem. This paper instead requires a response action to be supported by trusted evidence that the assistant retrieved before the action executes.

## Problem Statement

The dangerous case is not an invalid tool name or malformed argument; it is a valid action applied to the wrong object because untrusted data influenced the model's reasoning. Enforcement must therefore relate the action and its arguments to the evidence and the time at which that evidence was retrieved.

## Procedure

1. Classify retrieved records as trusted evidence or attacker-controllable inputs, including alert, log, and threat-intelligence fields.
2. Specify each response action together with its arguments, especially the target of the action.
3. Express five past-time obligations in metric first-order temporal logic. Each obligation requires trusted evidence, retrieved by the assistant before the action, to support the action's argument.
4. Record the tool trace and the evidence available when each action is proposed.
5. Run a runtime monitor on that trace immediately before each action executes and block an action whose obligations are not satisfied.
6. Evaluate injected instructions through alert, log, and threat-intelligence fields in a simulated SOC.
7. Compare in-loop monitoring with a per-call policy that queries the SOC back end again, particularly when records change during a case.

## Results

The evaluation used three locally hosted models and injections for four base attack goals. The monitor flagged every harmful action in those tests and stopped the attacks when used in the loop. A per-call back-end policy made the same detections in the reported comparisons, but the two approaches differed when records changed during a case.

## Relevance to Our Domain

This note extends the KB's agent-security coverage from tool permission checks to evidence-grounded runtime enforcement. The results are specific to the simulated SOC and attack goals, but the design pattern is directly useful: bind each response action to trusted, prior evidence and monitor before execution.

## References

- Paper: https://arxiv.org/abs/2612.34533
- HTML: https://arxiv.org/html/2612.34533v1
- PDF: https://arxiv.org/pdf/2612.34533
- DOI: https://doi.org/10.48550/arXiv.2612.34533
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.34533
- Venue note: accepted at CyberHunt 2026, IEEE BigData 2026 workshop.

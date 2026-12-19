---
title: 'When Automation Acts: Accountability Gaps in AI-Enabled SIEM/SOAR'
diataxis: Explanation
domain: security-privacy
topic: security-operations
source: 'arXiv: When Automation Acts: Accountability Gaps in AI-Enabled SIEM/SOAR
  (arXiv:2612.01969)'
source_url: https://arxiv.org/abs/2612.01969
date: 2026-12-03
keywords:
- knowledge-base
- security-operations
- security-privacy
- explanations
---
# When Automation Acts: Accountability Gaps in AI-Enabled SIEM/SOAR

## Overview
A conceptual analysis of how accountability breaks down when AI is embedded in **SIEM** (Security Information and Event Management) and **SOAR** (Security Orchestration, Automation and Response) systems deployed in security operations centers. The paper's central claim: current governance treats "AI-enabled cyber defense" as one category, but SIEM and SOAR are **distinct governance objects** with different decision authority, operational consequences, and accountability structures — and the gap widens precisely where automation moves from classifying events to acting on them.

## Why SIEM and SOAR Are Different Governance Objects
- **SIEM shapes analyst attention.** Its AI components prioritize, correlate, and suppress alerts — wrong outputs degrade human triage but do not directly change system state.
- **SOAR can act autonomously.** Its playbooks execute consequential interventions — account disabling, host isolation, traffic blocking — often without a human in the loop at execution time.

Collapsing both into "AI-enabled cyber defense" obscures where accountability actually attaches: an alert ranked too low and a host isolated by mistake have different harm profiles, different intervention windows, and different responsible parties.

## The Active-Decisional Accountability Gap
Using socio-technical systems theory and a conceptual analysis grounded in UK financial-services regulation, the paper develops the notion of an **active-decisional accountability gap**: as cybersecurity automation moves from *passive classification* (scoring/ranking) to *active intervention* (executing controls), responsibility fragments across at least four parties — **vendor, integrator, operator, and deploying organization** — with no single entity clearly answerable for a wrong automated action.

## Three-Part Accountability Taxonomy
The paper organizes the gap into three structural components:

1. **Explainability ceiling.** The depth of explanation an AI component can provide about *why it acted* is bounded by its architecture; accountability regimes that assume full explainability will systematically over-trust these systems.
2. **Configuration-to-authority gap.** Playbooks and rule configurations effectively delegate authority, but configuration artifacts are treated as operational settings rather than as grants of decision power — so the delegation itself rarely gets governance review.
3. **Intervention feasibility gap.** Even when a wrong automated action is detected, the window and means to intervene (rollback, re-enable, un-isolate) may not exist in practice, making after-the-fact accountability hollow.

## Human Factors as Structural Preconditions
The paper argues that automation bias, trust calibration, interface design, and operator deskilling are not peripheral usability concerns — they are **structural preconditions of effective oversight**. If analysts habitually rubber-stamp SOAR actions (automation bias) or lose the skills to verify them (deskilling), the accountability chain fails at the human link regardless of how well vendor/operator duties are contractually defined.

## Relevance to Our Domain
For teams deploying AI-assisted SOC tooling, this is a governance checklist in narrative form: which components only advise (SIEM-style) versus which act (SOAR-style), who owns playbook configuration as an authority grant, and whether rollback/intervention paths exist before the first autonomous action. It complements the KB's detection and incident-response notes by covering the accountability layer above them.

## References
- Paper: https://arxiv.org/abs/2612.01969
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.01969

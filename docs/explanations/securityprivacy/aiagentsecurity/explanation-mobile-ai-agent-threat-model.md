---
title: 'Security of Mobile AI Agents: Threat Models, Attack Scenarios, and Defense-in-Depth'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: arXiv
source_url: https://arxiv.org/abs/2612.40648
date: 2026-12-24
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Security of Mobile AI Agents: Threat Models, Attack Scenarios, and Defense-in-Depth

## Overview
Smartphone agents can read screens and notifications, access the clipboard, and inject touch or text across applications. This paper examines commercial deployments as privileged systems rather than treating them as ordinary chatbots. Its main concept is Remote AI Execution (RAIE): hijacking the natural-language control loop can make an agent perform privileged cross-app actions without first achieving native code execution.

## Problem Statement
Prompt injection is only one possible entry point. Exposed local components, unauthenticated inter-process communication, plaintext logs, UI race windows, and weak cloud isolation can turn attacker-controlled content into unauthorized actions or data exposure. The relevant question is where untrusted task data becomes a model instruction and where a planned action becomes a privileged effect.

## Key Contribution
- A reference architecture with four trust boundaries, B1–B4, and five security objectives, T1–T5.
- Seven attack scenarios derived from device testing, prior studies, and architectural analysis.
- Seven engineering defenses covering least privilege, provenance delimiters, hardware isolation, high-risk confirmation, and auditability.

## Technical Approach
B1 separates task data from control instructions; B2 covers device–cloud orchestration and egress; B3 covers the model-decision-to-action-executor transition; and B4 covers interactions with target apps and tools. The paper recommends checking caller identity, active session, target object, arguments, and live UI state before execution. It also calls for explicit confirmation for high-risk or irreversible actions and tamper-evident records linking the trigger, decision, authorization, and impact.

## Results
The evaluated commercial builds include concrete paths such as unauthenticated IPC, callback hijacking through logged identifiers, and an unsigned plugin loader. The paper’s examples show that an attacker can sometimes reach the agent’s privileged action interface directly; the findings are specific to the tested builds and should not be read as a universal assertion about every smartphone agent.

## Relevance to Our Domain
This is a systems-security explanation for mobile and cross-app agents. It complements the KB’s prompt-injection and mobile-agent notes by emphasizing the complete perception–decision–actuation path and defense at each trust boundary.

## References
- Paper: https://arxiv.org/abs/2612.40648
- HTML: https://arxiv.org/html/2612.40648
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.40648?fields=title,citationCount,year (citationCount 0 at check)

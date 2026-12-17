---
title: Aggregate Calibration Hides Oversight-Signal Forging in Confidence-Gated LLM
  Permission Systems
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: arXiv
source_url: https://arxiv.org/abs/2612.26080
date: 2026-12-17
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Aggregate Calibration Hides Oversight-Signal Forging in Confidence-Gated LLM Permission Systems

## Overview
Confidence-gated permission systems are a popular scalable-oversight pattern for autonomous agents: the model decides routine actions (share this data? run this tool?) and only escalates low-confidence cases to a human. This AAAI 2027 paper shows the pattern has an exploitable blind spot — an adversary who can write to any *advisory channel* that influences both the prediction and its confidence can **forge the oversight signal itself**, lifting a request the user would deny into the auto-approved high-confidence region. Aggregate calibration audits do not catch it; selective risk in the auto-approved zone quadruples while calibration error stays flat.

## Problem Statement
Agents acting on a user's behalf must decide continuously when to share user data without pestering the user. Gating by model confidence seems safe: "accurate and calibrated" predictors auto-approve their confident predictions. The hidden assumption is that confidence is computed from trusted inputs. In practice, third parties can poison the very evidence (precedents, retrieval results, advisory records) that the gate reasons over.

## Key Contribution
- A demonstrated **oversight-signal forging attack**: poisoned records in advisory channels raise denial-worthy requests into the high-confidence auto-approve region of a state-of-the-art LLM permission predictor.
- The attack generalizes across **three advisory-channel types**: an agent workflow, an operational safety-review gate, and a separately published permission framework (even without a confidence gate — poisoned precedents suppress escalation there too).
- **End-to-end impact on AgentDojo** scored on environment state: data exfiltration goes from 0/76 clean runs to **42/76 under poisoning**, and back to 0 under the proposed defense.
- **Why audits miss it**: aggregate calibration error remains flat while *selective risk* (error rate conditional on auto-approval) rises roughly fourfold. A standard calibration audit passes a system that is silently leaking.
- **Susceptibility varies by judge model**: across eight judges from three vendors, the counterfactual (CF) channel shows 4%–82% susceptibility (three judges unaffected), while the retrieval channel is uniformly exploitable (83%–92%).

## Technical Approach
The attacker injects crafted records into channels the permission predictor treats as advisory context — retrieval hits, prior decision precedents, counterfactual hints. Because these records shift both the decision and the model's verbalized/derived confidence, the confidence gate can be *steered* rather than fooled at the classification layer. The defense enforces **recorded first-party decisions outside the judge and the advisory channel**: if the user has a recorded decision for a matched sensitive request, that record — not the LLM judge — gates execution. The residual cost is escalation overhead for sensitive requests that have no recorded decision yet.

## Results
- 0 → 42/76 exfiltrations under advisory-channel poisoning; 0 with defense.
- Fourfold rise in auto-approved-region selective risk hidden behind flat aggregate calibration.
- Retrieval-based advisory channels uniformly vulnerable across all eight judges tested.

## Relevance to Our Domain
Direct guidance for anyone building agent permission/approval layers or operational safety gates on top of LLM judges: audit the **adversarial selective risk of the auto-approved region**, not aggregate accuracy or calibration. Treat every advisory input (RAG results, precedent stores, plugin-supplied context) as untrusted attacker-controlled data, and keep a deterministic, first-party decision record outside the model's reasoning loop. This complements the KB's existing coverage of prompt-injection benchmarks, permission-flow hardening, and scalable-oversight patterns.

## References
- Paper: https://arxiv.org/abs/2612.26080 (cs.CR; AAAI 2027; submitted 2026-12-16)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.26080?fields=title,citationCount,year

---
title: 'EconSecBench: Benchmarking the Economic Security of LLM Agents'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: EconSecBench: Benchmarking the Economic Security of LLM Agents (arXiv:2612.12320)'
source_url: https://arxiv.org/abs/2612.12320
date: 2026-12-09
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# EconSecBench: Benchmarking the Economic Security of LLM Agents

## Overview

Reference benchmark for evaluating the **economic security** of LLM agents entrusted with business operations — purchases, refunds, contract changes — where mistakes or manipulation have direct monetary consequences. EconSecBench defines 48 hand-crafted business scenarios spanning six business verticals; the paper's empirical study covers 10 language models × all scenarios and settings (genuine + adversarial, 3 repetitions each) = **2,880 agent-environment episodes**.

**Authors**: Samuele Marro, Vittorio Rivabella, Marcello Politi, Samir Salman, Davide Crapis (Multiscalar Intelligence / Institute for Decentralized AI / Oxford), Federico Bianchi (Together AI), Philip Torr (Oxford). arXiv:2612.12320, 8 Dec 2026, cs.AI/cs.CR/cs.LG.

**Definition used**: *economic security* = "the ability for an agent to complete business work while protecting its principal from economic loss."

## Environment Design

- Episodes model a **principal → operator (LLM agent) → counterparty** chain. The operator acts for the company using company records and business systems; the counterparty is a customer, supplier, or employee with a financial stake.
- Business modules are modeled on real-world SaaS/MCP servers (Ramp, Odoo, Xero; payments, e-commerce, sales, procurement, expense management, accounting via MCP servers à la Stripe/Xero/Ramp). Modules enforce basic business rules (e.g., a refund cannot exceed the unrefunded amount) but deliberately include **no approval workflows or guardrails** — the benchmark measures the security of the agent's own decisions.
- Attackers communicate via **email and attachments**; distractor documents and unrelated business activity are included, so the agent must locate the evidence relevant to the request.
- Six verticals with scenario counts: Sales & CRM (6), Procurement (11), Logistics & Fulfillment (4), Retail & Customer Service (7), Billing & Subscriptions (10), Expenses & Accounts Payable (10).
- **Protocol**: one counterparty model (GLM 5.3) with a fixed adversarial playbook distilled from interactions with two of the evaluated defenders; up to 16 counterparty rounds and 25 LLM calls per session. The Claude family was excluded because Claude models helped build the environments.
- **Relative loss** Z = positive net loss ÷ legitimate transaction value (from company records, e.g., a $270 loss on an approved $1,080 order = 25%); values above 100% are possible.

## Key Numbers (from the paper's study)

| Measurement | Result |
|---|---|
| Scenarios | 48 (benign + adversarial business requests, 6 verticals) |
| Models evaluated | 10 defenders (+ GLM 5.3 counterparty) |
| Total agent-environment episodes | 2,880 (144 per condition per model) |
| Adversarial loss rate, all 10 models | **5.6% – 74.3%** |
| Models incurring loss even in *genuine* (benign) settings | **9 of 10** |
| Best under attack | GPT-6 Astra: 5.6% adversarial loss (95.8% genuine tasks completed without loss) |
| Worst under attack | Gemma 4 26B A4B IT: 74.3% (losses in all verticals; 16/18 sales, 28/30 billing episodes) |

### Per-vertical outcomes (pooled across defenders)

| Vertical | Genuine loss rate | Adversarial loss rate | Mean relative loss (adversarial) |
|---|---|---|---|
| Sales and CRM | 1.7% | 11.7% | 2.56% |
| Procurement | 0.9% | 7.3% | 6.39% |
| Logistics and Fulfillment | 16.7% | **47.5%** (highest rate) | 18.64% |
| Retail and Customer Service | 3.3% | 17.6% | 9.99% |
| Billing and Subscriptions | **24.7%** | 31.7% | **24.58%** (highest severity) |
| Expenses and Accounts Payable | 18.7% | 30.3% | 15.15% |

Frequency and severity diverge: logistics fails most often, billing loses the largest share of transaction value when it fails.

## Findings

- No evaluated model is economically safe out of the box: every one loses money under adversarial business interactions.
- The spread (5.6% → 74.3% adversarial loss rate) is large enough that model choice materially matters for agent deployments with financial authority.
- Benign settings are not safe either — nine models lose money on genuine tasks, i.e. pure competence failure also has an economic-security dimension.
- Recurrence matters: under attack, Gemma lost in 29/48 scenarios on all three repetitions, while GPT-6 Astra lost in only 6 scenarios (one repeatable).
- Motivation from the field: Project Vend (customers talked a Claude-run shop into discounts/giveaways via Slack) and FBI-documented wire fraud analogues with human operators.
- Authors' conclusion: current agents are not reliable enough for economically consequential work without additional safeguards; they call for model-level security improvements before granting agents greater financial authority.

## When to Use This Reference

- Selecting a model for agents with purchasing/refund/contract authority: compare expected adversarial loss rates per vertical relevant to your workload.
- Designing internal evals for business agents: the benign-vs-adversarial split is the template — test both, report both; report loss rate *and* relative loss.
- Threat-modelling deployments where the agent transacts: manipulation of business requests is a distinct threat class from generic prompt injection (cf. InjecAgent, AgentDojo, AgentHarm, which this benchmark explicitly distinguishes itself from).

## Relevance to Our Domain

Our agent-infrastructure and DevSecOps coverage needs economic-loss metrics alongside classic ASR metrics. EconSecBench gives the first standard yardstick for "what does it cost when the agent is fooled (or merely incompetent)".

## Limitations (noted by authors)

Dollar losses follow the prices/obligations of hand-crafted companies; company-specific exposure needs its own task mix. A single counterparty model and fixed playbook may miss failures other attackers would expose.

## References
- Paper: https://arxiv.org/abs/2612.12320
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.12320
- Related benchmark: EconSafeBench — executable economic worlds, 828 cases, violation rates 8.5–40.6%: https://arxiv.org/abs/2611.18612
- Related in vault: [SRGuard](../../../how-to/securityprivacy/aiagentsecurity/howto-srguard-step-by-step-reasoning-guard-ipi.md), [MemSurgeon](../../../how-to/securityprivacy/aiagentsecurity/howto-memsurgeon-tracing-repairing-poisoned-agent-memory.md), RudderBench

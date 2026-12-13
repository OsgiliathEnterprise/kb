---
title: 'When Failures Are Treated as Successes: A Contract-Guided Study of Agent Integrations'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: When Failures Are Treated as Successes: A Contract-Guided Study of
  Agent Integrations (arXiv:2612.10809)'
source_url: https://arxiv.org/abs/2612.10809
date: 2026-12-08
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# When Failures Are Treated as Successes: A Contract-Guided Study of Agent Integrations

## Overview
This SANER 2027 paper documents a subtle but dangerous class of defect in agent frameworks: when a tool call fails, the framework's **format-conversion layer** (protocol → runtime) can produce an object that still carries the error text, while the host framework's bookkeeping marks the call as **successful**. The agent then keeps reasoning on a "successful" result that is actually a failure — silently corrupting downstream policy decisions. The study covers nine conversion paths across five open-source implementations: Microsoft Agent Framework (Python and Go), Google ADK, LlamaIndex, and BeeAI TypeScript.

## Problem Statement
Agent stacks are layered: MCP/protocol messages are parsed, converted into runtime objects, then passed to consumers that decide retries, budgets, and continuation. If any conversion in this chain loses the *failure status* (as opposed to the error *text*), the consumer's success check evaluates true. Existing tests usually exercise a single converter in isolation, so composed conversions and the policy state they feed go unvalidated.

## Method
The author combines **contract analysis** (what each conversion is supposed to preserve) with three matched executions per path:
1. a failed tool call through the original converter,
2. the same failure routed through the host's dedicated error channel,
3. a successful control call.

Targeted converter edits and public-API reruns isolate the downstream effects on outgoing requests and runtime policies.

## Key Findings
- **MAF Python**: two adjacent serializers independently drop the failure status. Fixing only the first restores the wire-level error, but the outgoing Bedrock request is still marked successful; an **empty error string survives both fixed serializers yet still evaluates to success** at the consumer.
- **MAF Go**: full MCP failure payloads survive, but an alternative error-channel mapping changes consecutive-error **budget behavior**. Across 90 sequence-limit combinations (270 instrumented runs), identical continue decisions still concealed divergent internal failure counters.
- Contract analysis classifies the nine paths as: **one directly supported defect, five conditional cases, two unresolved ordinary-return paths, and one permitted policy contrast**.

## Practical Takeaways
- Conversions between protocol and runtime formats must **preserve failure status as a first-class field**, not just error text — an empty or missing error string is a dangerous proxy for success.
- Regression tests must span **composed conversions** (multiple layers together) and inspect **step-level policy state** (retry budgets, failure counters), not just the visible continue/stop decision.
- Two runs can make identical continue decisions while carrying different internal failure counters — telemetry on decisions alone will not catch this class of bug.

## Relevance to Our Domain
Directly applicable to our own agent infrastructure (Hermes-style tool-calling stacks, MCP gateways, multi-framework deployments): any place where tool results are re-serialized between layers is a candidate for silent failure laundering. The matched-execution methodology (failure via converter vs. failure via error channel vs. success control) is a cheap template for auditing our own converters.

## References
- Paper: https://arxiv.org/abs/2612.10809 (cs.SE, accepted at SANER 2027)
- Artifact: https://github.com/chuzhitairan/failure-identity-preservation (tag saner2027-camera-ready)
- Related in vault: agent-fault-masking-telemetry diagram, `explanation-agent-recovery-harm-beyond-duplicate-calls.md`

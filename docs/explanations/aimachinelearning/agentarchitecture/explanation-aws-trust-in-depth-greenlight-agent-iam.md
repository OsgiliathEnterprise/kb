---
title: 'AWS Trust in Depth: IAM for Agents, Greenlight, and Enforcement Outside the
  Model'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: DEV.to Tech News
source_url: https://dev.to/mech_app_ai/aws-trust-in-depth-iam-for-agents-greenlight-and-enforcement-outside-the-model-2hkn
date: 2026-12-20
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# AWS Trust in Depth: IAM for Agents, Greenlight, and Enforcement Outside the Model

AWS published its **Trust in Depth** architecture reference on 2026-12-16,
alongside the general availability of **AWS Greenlight**. It is the first
first-party AWS document that treats agent authorization as a distinct problem
from human IAM, and it names concrete primitives rather than gesturing at
"guardrails". See the diagram
[[aws-trust-in-depth-greenlight-callgraph.excalidraw]] for the call graph.

The core argument: **agents inherit the blast radius of whatever role they run
under**, and that blast radius grows with every tool added. The answer is not
read-only agents forever — it is decomposing authorization into four questions,
each enforced at a different layer.

## The four-question framework

1. **Who is the agent?** Identity — a verifiable, scoped IAM identity, not the
   operator's credentials forwarded through a prompt.
2. **What is it allowed to do?** Scope — permissions attached to the agent's
   session, not inherited from the orchestration layer's ambient role.
3. **What can't be undone?** Reversibility classification — actions tagged
   *before* execution; irreversible actions require a separate approval path.
4. **Where is enforcement?** Out-of-band — the downstream service, not the
   model, is the final check.

The worked example throughout is airline rebooking: releasing the original seat
makes the action irreversible, and that single property changes the whole
authorization path.

## IAM for agents vs standard role assumption

Standard role assumption gives a process one session token scoped to a role for
its lifetime — every tool call inherits the same permissions, so a mid-session
compromise or a prompt-injected tool call puts the full role in play.

IAM for agents introduces **per-invocation scoping**:

- A short-lived session token **per tool call**, not per session.
- The token is scoped to the specific action the tool is about to perform,
  derived from the tool's **declared permission set at registration time**.
- The orchestrator cannot widen the token scope at runtime — scope is fixed
  when the tool is registered in Bedrock.

This limits lateral movement: a manipulated call to a billing tool carries no
read access to the customer database, even if the orchestration role does.
**What it does not solve:** a legitimate tool called with a malicious payload.
Scoping controls *which* tools run, not *what arguments* they receive — input
validation remains the operator's problem.

## Greenlight: a synchronous approval gate in the call graph

Greenlight sits between the orchestrator's decision to invoke a tool and actual
execution. Key implementation details:

- It evaluates a **policy document attached to the tool**, not a prompt
  instruction — the policy is invisible to the model, so the model cannot
  reason its way around it.
- Approval requests go to a queue: synchronous from the orchestrator's side,
  asynchronous for the human within a configurable window.
- On timeout the default is **fail safe**: the call is blocked and an error is
  returned; the model cannot retry around Greenlight.
- The approval payload carries full tool-call arguments, agent identity, and
  reversibility classification — the approver sees *what will happen*.

Independent coverage adds that Greenlight uses **automated reasoning** to
enforce agent boundaries, with enforcement living in the policy engine of
**Amazon Bedrock AgentCore Gateway** or in **Strands Box** (an open-source
sandbox).

## Reversibility classification

Not a binary — a spectrum set **at tool registration time**, never at runtime
(so the model cannot reclassify an action to bypass the gate):

- **Fully reversible:** reads, drafts, search → auto-approve.
- **Partially reversible:** e.g. sending email (follow-up possible, recall
  not) → approval depending on audience/content sensitivity.
- **Irreversible:** rebooking, financial writes, account deletion → always
  require approval or are blocked.

## Enforcement outside the agent

The downstream service is the final authority: the booking API validates the
agent's scoped token against IAM itself, and rejects the call if the token
lacks `booking:modify`, regardless of what the orchestrator claims. Same
principle as never trusting a client-side authorization check — the model's
*reasoning* about whether it should act is not the enforcement layer; the
resource that owns the action is.

## Failure modes to plan for

- **Approval fatigue** — over-tagging irreversible actions leads to
  rubber-stamping; expect degraded review quality within weeks above ~50
  irreversible approvals/day without tiered auto-approval.
- **TTL misconfiguration** — too short fails legitimate workflows (under two
  minutes produces frequent false failures in business hours); too long holds
  open sessions and queues.
- **Tool registration drift** — an API that gains a destructive endpoint after
  registration leaves the declared Bedrock scope stale; the downstream IAM
  policy is the backstop only if kept in sync.
- **Agent-to-agent trust** — propagation when Agent A (with `booking:modify`)
  spawns Agent B is left unspecified; open question for multi-agent systems.
- **Greenlight as SPOF** — queue down means all irreversible actions block
  (correct fail-safe behavior, but treat queue health as a tier-one dependency
  in any hard-SLA workflow).

## When to adopt (and when not to)

**Use it when:** ≥3 tools with irreversible side effects; approval SLA ≥5
minutes (the async queue is built for human review cycles, not sub-minute
automation); compliance-grade audit independent of model reasoning (SOC 2,
PCI); multi-tool Bedrock agents needing blast-radius control beyond read-only.

**Defer when:** the agent is fully sandboxed and reversible by design; your
latency budget is under ~500 ms end-to-end (Greenlight's synchronous wait adds
irreducible RTT); fewer than five irreversible actions per week (manual review
outside the loop is simpler); you are not on Bedrock — porting means building
your own approval gate and per-call token scoping.

The transferable ideas — reversibility classification at registration,
enforcement at the downstream resource, out-of-band approval gates — hold up
on any orchestration stack.

## References

- Original analysis: [AWS Trust in Depth: IAM for Agents, Greenlight, and Enforcement Outside the Model](https://dev.to/mech_app_ai/aws-trust-in-depth-iam-for-agents-greenlight-and-enforcement-outside-the-model-2hkn)
- Primary source: [Trust in Depth at work: Let agents do more, on your terms](https://aws.amazon.com/blogs/machine-learning/trust-in-depth-at-work-let-agents-do-more-on-your-terms/) (AWS ML Blog, 2026-12-16)
- Related: [[explanation-agent-guardrail-stack]], [[howto-intent-bound-authorization-mcp-tool-calls]], [[explanation-agent-fleet-data-residency-routing]]

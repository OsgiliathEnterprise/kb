---
title: 'Idempotent Agent Tool Calls: Surviving the Timeout-After-Write'
diataxis: How-to Guide
domain: ai-machine-learning
topic: agent-architecture
source: DEV.to Tech News
source_url: https://dev.to/agenttwin/my-ai-agent-refunded-a-customer-twice-after-a-timeout-how-to-catch-it-before-it-ships-2lp2
date: 2026-12-15
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- how-to
---
# Idempotent Agent Tool Calls: Surviving the Timeout-After-Write

An AI agent that calls a money-moving API (refund, charge, send) can execute the action **twice with no error anywhere in the logs**. The classic cause is not a bug in the agent's logic — it is a **timeout after a successful write**. This note records the failure mode, the idempotency fixes, and the fault-injection test that catches it before ship. (Source article is written by the author of a commercial twin-testing tool; the fix pattern works without it and the vendor-neutral parts are what this note keeps.)

![Timeout-after-write double refund](idempotent-agent-timeout-after-write.svg)

## The failure mode: timeout after a successful write

1. The agent calls the refund API.
2. The provider **saves** the refund and starts to reply.
3. The reply is lost, or arrives after the client's timeout.
4. The code — or the agent's own retry loop — sees an error and calls the refund API **again**.
5. There are now two refunds and no error anywhere.

The HTTP call "failed", so nothing crashed. The only evidence lives in the **provider's final state**, which is why log review looks clean: the agent's view of the world (call failed) and the provider's view (two refunds) silently diverge. This is a distributed-systems hazard (ambiguous ACK), not an AI-specific one — but agent loops make it easier to hit because the "retrier" may be a model re-deciding to call the tool.

## Fix the cause

- **Send an idempotency key with every side-effecting call**, derived from the **business action** — e.g. `refund:{order_id}:{request_id}` — never a random value created inside the retry loop. A fresh key per attempt makes each retry look like a *new* action and defeats deduplication entirely.
- **Retry a timeout with the same key and the same parameters.** Stripe documents this contract for its API (see References). Note that Stripe idempotency keys **expire after 24 hours**, so reconcile anything older by *looking the refund up* instead of retrying blindly.
- **Keep retries in the tool wrapper, not in the model's loop.** A model that re-phrases or re-composes the call (different parameter order, reformatted body) defeats exact-match deduplication. Deterministic retry inside the wrapper; the model only ever sees the wrapper's final result.
- **Check your own ledger before refunding** when the provider has no idempotency support — query for an existing refund for the same `(order_id, request_id)` first, and treat your ledger as the source of truth.

## Catch it before it ships: replay the moment, don't read logs

The detection technique is to **replay exactly that moment in a test and count refunds** — not to inspect logs afterwards. Inject the failure class into a stand-in ("twin") of the third-party API:

- write succeeds, **reply is lost** (client timeout)
- provider returns a **500** after saving
- provider **answers slowly** (past the client timeout)
- provider **delivers the event twice** (duplicate webhook/delivery)

The agent's real code runs against the twin; the check is the **final state on the provider side** (number of refunds), not the absence of exceptions. Example report shape: `$48.00 per incident — agent refunded ch_at_1001 twice`, with evidence pinning the duplicated write to `server.js:51` (file and line of each `POST /v1/refunds`).

Tooling that automates this loop (e.g. AgentTwin via MCP, `claude mcp add --transport stdio agenttwin -- npx agenttwin mcp`, then `check_change` / `find_and_fix`) is one option; `npx agenttwin --fix` demonstrates the safer pattern: propose patch → rerun the same failure set → **keep the patch only if all failure modes now pass**. Two vendor-side limits worth copying into any harness design:

- A twin covers only the operations it implements; an unsupported call must answer `501` and mark the run **incomplete**, never *passed*.
- A pass means "the checks held under the failures tested" — it is not proof of general correctness.

## Checklist

- [ ] Every side-effecting tool call carries a **business-derived idempotency key**
- [ ] Retries use the **same key + same parameters**, inside the **tool wrapper**
- [ ] Key-expiry windows (Stripe: 24 h) have a **lookup/reconcile** path, not blind retry
- [ ] A fault-injection test exists that injects **timeout-after-write** and asserts on **provider-side state** (action count)
- [ ] Duplicate delivery (webhooks/events) is in the injected failure set
- [ ] Unsupported/mocked-out operations fail the run as *incomplete*, not *passed*
- [ ] The caught bug becomes a **per-PR regression check**

## Related KB notes

- [[explanation-agent-recovery-harm-beyond-duplicate-calls]] — research view: agent recovery harms go beyond duplicate calls
- [[explanation-threat-model-agent-payment-card]] — payment-card threat model for agents
- [[example-agent-durable-execution-sqlite-wal]] — durable execution state for agents

## References

- **Original article:** [My AI agent refunded a customer twice after a timeout. How to catch it before it ships](https://dev.to/agenttwin/my-ai-agent-refunded-a-customer-twice-after-a-timeout-how-to-catch-it-before-it-ships-2lp2) — DEV.to Tech News, 2026-12-15
- **Stripe idempotent requests (canonical key/retry contract):** [Idempotent requests — Stripe API docs](https://docs.stripe.com/api/idempotent_requests)

---
title: Model Chargeback Deadlines as an Explicit State Machine
diataxis: Explanation
domain: system-design
topic: Payments
source: DEV.to Tech News
source_url: https://dev.to/chargebacks911/modeling-chargeback-deadlines-as-a-state-machine-in-your-backend-3cne
date: '2026-12-30'
keywords:
- knowledge-base
- Payments
- system-design
- explanations
---
# Model Chargeback Deadlines as an Explicit State Machine

A chargeback is a long-running workflow driven by clocks owned by the cardholder's bank, card network, and processor. Modeling it as a flag on a settled payment loses deadline and audit information.

![Chargeback deadline state machine](chargeback-deadline-state-machine.svg)

## Core design decisions

- Use explicit states such as `inquiry`, `needs_response`, `evidence_submitted`, `accepted`, `won`, `lost`, `pre_arbitration`, `arbitration`, and `expired`.
- Make `expired` a real state so a missed response deadline is visible to alerts and postmortems.
- Treat terminal states as soft: corrections and escalation can reopen a case.
- Store the processor's `due_by` verbatim in UTC. Derive an earlier internal deadline to allow for upload failures, time zones, weekends, and holidays.
- Store money in integer minor units and keep held funds, losses, and fees in separate ledger entries.

A useful dispute record includes `processorDisputeId` as an idempotency key, `chargeId`, raw `reasonCode`, `state`, `processorDueBy`, `internalDueBy`, `openedAt`, `lastProcessorEventAt`, and an optimistic-lock `version`. Append every transition to an audit table with its cause and event ID.

## Webhook and reconciliation rules

1. Deduplicate processor events and upsert by `processorDisputeId`; events can arrive out of order.
2. Reject stale updates using `lastProcessorEventAt`, while retaining the event for audit.
3. Allow only valid state transitions and alert on illegal ones.
4. Reconcile open disputes against the processor API on a schedule because webhooks can be duplicated, reordered, or missing.

The article's example uses a three-business-day internal buffer and escalation thresholds at 0, 48, and 120 hours. Those are configurable policy choices, not card-network rules; the processor deadline remains authoritative. Network filing and response windows also vary and must not be hard-coded as universal constants.

## References

- [Original article: Modeling Chargeback Deadlines as a State Machine in Your Backend](https://dev.to/chargebacks911/modeling-chargeback-deadlines-as-a-state-machine-in-your-backend-3cne)
- [Stripe dispute lifecycle and evidence documentation](https://docs.stripe.com/disputes)

---
title: Build an Audit Trail for Deferred No-Show Charges
diataxis: Explanation
domain: system-design
topic: Payments
source: DEV.to Tech News
source_url: https://dev.to/chargebacks911/building-a-dispute-proof-audit-trail-for-deferred-no-show-charges-5c90
date: '2026-12-30'
keywords:
- knowledge-base
- Payments
- system-design
- explanations
---
# Build an Audit Trail for Deferred No-Show Charges

A deferred charge has two moments that must both be reconstructable: when the customer agreed to the policy and when the system later charged the stored card. Mutable policy references and current configuration make that history impossible to prove.

![Deferred charge evidence chain](deferred-charge-evidence-chain.svg)

## Data model principles

- `policy_versions`: immutable rendered text, SHA-256 content hash, fee rule, cancellation window, time zone, and effective date.
- `bookings`: a foreign key to the exact `policy_version_id`, plus party size, slot start, channel, and creation time.
- `policy_acknowledgments`: explicit user action, method, UI component, content hash, request metadata, and **server** timestamp.
- `booking_events`: append-only cancellation, reminder, check-in, no-show, and waiver timeline.
- `stored_credentials` and `fee_charges`: link the merchant-initiated charge to the original customer-initiated transaction and store a `calculation_trace`.

Revoke application-role `UPDATE` and `DELETE` on policy versions, acknowledgments, and booking events. Corrections become new rows rather than edits.

## Write-path rules

1. Verify that the client-rendered hash matches the policy version attached to the booking; reject a mismatch and require an explicit interaction rather than a default-true checkbox.
2. Compute any fee from the booking's snapshotted policy and event timeline, never from current settings. Store inputs, formula, and result in `calculation_trace`.
3. Record waivers as new events with actor and reason instead of deleting charges.
4. Preserve the policy time zone and test cancellation windows across DST boundaries.
5. Freeze an evidence bundle when the charge occurs so dispute tooling can select records by reason category.

This design improves reconstructability but does not by itself guarantee that a charge is contractually enforceable; processor rules and applicable law still matter.

## References

- [Original article: Building a Dispute-Proof Audit Trail for Deferred No-Show Charges](https://dev.to/chargebacks911/building-a-dispute-proof-audit-trail-for-deferred-no-show-charges-5c90)

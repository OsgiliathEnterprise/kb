---
title: 'Live Pass Updates: Apple Wallet Push-and-Fetch vs Google Wallet Server-Side
  Sync'
diataxis: Explanation
domain: programming
topic: web-realtime
source: DEV.to Tech News
source_url: https://dev.to/stowcards/how-live-pass-updates-work-in-apple-wallet-and-google-wallet-15ip
date: 2026-12-09
keywords:
- knowledge-base
- web-realtime
- programming
- explanations
---
# Live Pass Updates: Apple Wallet Push-and-Fetch vs Google Wallet Server-Side Sync

A loyalty pass that shows a stale point balance is a support ticket. Two wallet platforms solve "the balance changed at the till, show it on the phone now" with **opposite ownership models**: Apple Wallet passes are *client-held documents* updated by a push-and-fetch protocol against your own web service; Google Wallet cards are *server-side objects* on Google's servers that you edit in place. One business event must fan out into both protocols.

## Apple Wallet: you own the sync protocol

A pass carries a `webServiceURL` and an `authenticationToken`; the pass type identifier + serial number uniquely identify it. Updating is a **cooperative 4-step protocol** (device ↔ Apple ↔ your server):

1. **Register on install** — the device POSTs to
   `POST /v1/devices/{deviceLibraryIdentifier}/registrations/{passTypeIdentifier}/{serialNumber}`
   with header `Authorization: ApplePass {authenticationToken}` and a JSON body containing the device's APNs **push token**. Your server stores a device table (library ID + push token), a pass table (pass type ID, serial, **last-update tag**), and a many-to-many registrations table. Wrong token → `401`; the device library identifier (not the UDID) is the device's shared secret for the serial-numbers call.
2. **Nudge, never deliver** — on change, send an APNs push with an **empty JSON payload `{}`** to every registered token. Deliberate: pushes aren't guaranteed and **coalesce** — a burst of five updates may arrive as one wake-up, so the push can only say "something changed", never carry data. Three headers matter more than the payload: `apns-topic` = the **pass type identifier** (not a bundle ID), `apns-push-type: background`, `apns-priority: 5`; and the push must be signed with the **same Pass Type ID certificate** that signed the pass. Get any wrong and **APNs still returns success** — the #1 cause of "integration looks healthy, pass never updates". Delete registrations when APNs reports an invalid token.
3. **Ask what changed** — the device GETs the registrations collection with `?passesUpdatedSince={lastTag}` and receives `{"serialNumbers": [...], "lastUpdated": "..."}`. The tag is **opaque to Wallet**: it only compares ordering, so a monotonic counter works as well as a timestamp — but it must advance on every real change (a tag that fails to advance means the device concludes nothing happened). It's `If-Modified-Since` for a *collection*, not a monolith.
4. **Fetch the pass** — per serial, the device GETs a freshly signed `.pkpass` (new manifest + signature; the old signature no longer matches changed field values); `304` against `If-Modified-Since` is the correct no-op answer. **Only a changed field value raises the lock-screen alert** — change messages fire per field `changeMessage` format string (e.g. `"Gate changed to %@"`), so vendor implementations that want arbitrary campaign text put it in a dedicated "Latest update" field that always changes.

## Google Wallet: edit the object in place

The card object lives on Google's servers. You call the JWT/OAuth object API to patch fields and Google syncs devices; Google tells you when a user saves or removes the card, so you **only update saved cards** — no wasted calls for a user who chose the other wallet. No registration tables, no push certificates, no coalescing concerns: state ownership moved server-side, at the cost of depending on Google's availability.

## The server-side patterns both models share

From the Stow Cards implementation write-up (the vendor blog behind this article):

- **Single source write, derived fan-out**: the balance changes in one database operation (concurrent till updates both count, balance never goes negative); pass update, push, and message all *derive* from that one write.
- **Idempotency by request reference**: scanner-app and API calls carry a unique reference so a retried request after a dropped connection cannot double-add points — classic at-least-once transport + exactly-once effect.
- **Durable retry with backoff**: an "update needed" flag is written before dispatch; if the push/edit fails, a background job retries with increasing delay so a brief outage doesn't strand a customer on a stale number.
- **Tier logic inside the same step**: crossing a tier target changes the tier and swaps in the tier-upgrade message *in the same transaction*.
- **Observability**: per-member activity timeline (pass updated / push delivered per device / Google card updated / installs) exportable as CSV; the points API returns accepted-push counts and a `pass.updated` webhook fires after each update — your audit trail, because Apple gives you none (APNs "success" ≠ Wallet acted).

## Design lessons for any push-updated client artifact

- Push = wake-up hint; the *source of truth fetch* must be pull-based and conditional (update tags / ETags), because pushes are lossy, coalesced, and unauthenticated end-to-end.
- Keep the decision **whether to notify** separate from the **data change**: a "notify on every change" toggle that only suppresses alerts must still let the value sync (Google card changes silently; Apple pass refreshes on next check-in).
- Test on real devices (the simulator never registers for updates) and assert on your own webhook/timeline, not on APNs acceptance.



## References

- [How live pass updates work in Apple Wallet and Google Wallet (Stow Cards, DEV.to, Dec 2026)](https://dev.to/stowcards/how-live-pass-updates-work-in-apple-wallet-and-google-wallet-15ip)
- [Apple — Adding a Web Service to Update Passes](https://developer.apple.com/documentation/walletpasses/adding-a-web-service-to-update-passes)
- [Apple — Register a Pass for Update Notifications](https://developer.apple.com/documentation/walletpasses/register-a-pass-for-update-notifications)
- [Apple Wallet Developer Guide — Updating a Pass](https://developer.apple.com/library/archive/documentation/UserExperience/Conceptual/PassKit_PG/Updating.html)
- [Passmint — Apple Wallet Pass Update Web Service (apns header gotchas)](https://passmint.com/blog/apple-wallet-pass-update-protocol)
- Related in this vault: [Scaling Real-Time APIs with WebSockets, SSE, and Redis Pub/Sub](../../../how-to/programming/webrealtime/howto-scale-websocket-sse-redis-pubsub.md)

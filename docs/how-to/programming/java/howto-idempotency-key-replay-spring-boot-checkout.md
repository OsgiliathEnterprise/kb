---
title: How to Make Idempotency Keys Recover Lost Responses in a Spring Boot Checkout
  API
diataxis: How-to Guide
domain: programming
topic: java
source: DEV.to Tech News
source_url: https://dev.to/shitanshu686/i-fixed-an-idempotency-bug-in-my-spring-boot-e-commerce-backend-l4i
date: 2026-10-12
keywords:
- knowledge-base
- java
- programming
- how-to
---
# How to Make Idempotency Keys Recover Lost Responses in a Spring Boot Checkout API

## The bug

A common first implementation of an `Idempotency-Key` header for a checkout endpoint returns **HTTP 409 Conflict** whenever the key is reused. That prevents duplicate orders — but it has a fatal edge case:

1. Customer submits checkout; backend creates the order and **commits the transaction**.
2. A network failure prevents the HTTP response from reaching the customer.
3. Customer retries with the same key.
4. Backend returns 409 — the duplicate is prevented, but the customer **can never recover the result** of the successful checkout. The server knows the order succeeded; the client does not.

The fix principle: **a retry must be able to recover the original result, not merely discover that the key was used.**

## The three-way state distinction

Concurrent requests can arrive with the same key *before* the first request finishes. If both threads check the key before either claims it, both may try to process the checkout. A reliable implementation must distinguish three cases with **atomic state management** (not a plain `if` on key existence):

| Situation | Response |
| --- | --- |
| Completed request, **identical payload** | Replay the stored result (same order ID, `Idempotency-Replayed: true` header) |
| Same key, **different payload** | Reject with **HTTP 422 Unprocessable Content** |
| Request **still in progress** | Block/queue the second execution (in-flight protection) |

## How the fix works

1. **Completed-response replay.** A repeated key with the same payload returns the previously completed result. The original order ID is preserved, so a lost response is recoverable.
2. **SHA-256 payload fingerprinting.** The checkout payload is fingerprinted with SHA-256; a key reused with a *different* payload is rejected with 422, so one key can't silently be reused across two different checkouts.
3. **Explicit replay header.** Replayed responses carry `Idempotency-Replayed: true` so clients can distinguish a replay from a fresh execution.
4. **In-flight protection.** The `PROCESSING` state is claimed atomically so concurrent duplicates can't independently start the same checkout. For a **multi-instance** deployment the key claim must go through shared atomic storage (e.g. a DB row with `INSERT ... ON CONFLICT`, or a lock service) — a local in-memory lock is not enough when requests can land on different instances.

## Protocol clarifications verified on 2026-12-30

The current IETF specification work is **draft-ietf-httpapi-idempotency-key-header-09**, not RFC 9407 (RFC 9407 defines Tetrys, an unrelated network-coding protocol). The draft defines `Idempotency-Key` as an Item Structured Header Field whose value is a String and recommends a UUID or similarly random identifier.

A key must not be reused with a different request payload. A resource may store a payload fingerprint to detect mismatch, but the fingerprint's coverage and duplicate-request behavior should be documented; a partial fingerprint can treat different requests as duplicates. The resource should also publish its key-expiration policy. These protocol considerations complement, but do not replace, atomic claim/in-flight handling and durable response storage in a multi-instance Spring Boot deployment.

Stripe's public API documentation provides a useful implementation comparison: API v1 saves the first response after endpoint execution begins and returns that saved response on retries, while parameter mismatches are rejected. Stripe-specific retention and API-version behavior should not be copied blindly into a custom service.

## Acceptance test

The decisive test encodes the original bug:

1. Submit a checkout request.
2. Let the order transaction **commit**.
3. **Drop the HTTP response** (simulate network loss).
4. Retry with the original key and identical payload.
5. Assert the **original order ID** is returned, only one order exists, and stock was decremented exactly once.

Also test: concurrent retries with the same key; same key with a different payload (must be 422).

## Key lesson

Rejecting a duplicate request does not make the checkout reliable. Idempotency must account for **network failures, transaction commits, concurrent execution, and retries** — the original request may have succeeded even when the client never received its response. Tech stack in the source project (ShopEase): Java, Spring Boot, Spring Data JPA, MySQL.

![Diagram 1 — howto-idempotency-key-replay-spring-boot-checkout](howto-idempotency-key-replay-spring-boot-checkout-excalidraw-1.svg)

## References

- [I Fixed an Idempotency Bug in My Spring Boot E-Commerce Backend (DEV.to)](https://dev.to/shitanshu686/i-fixed-an-idempotency-bug-in-my-spring-boot-e-commerce-backend-l4i)
- [IETF draft-ietf-httpapi-idempotency-key-header-09: The Idempotency-Key HTTP Header Field](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/) — active Internet-Draft, updated 2026-11-21; not an RFC
- [Idempotent requests (Stripe API v1 documentation)](https://docs.stripe.com/api/idempotent_requests)

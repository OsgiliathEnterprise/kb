---
title: 'How to Make Webhook Handlers Idempotent: Atomic Claim, Release on Failure,
  Take Over Stale Claims'
diataxis: How-to Guide
domain: backend-engineering
topic: event-driven-architecture
source: dev.to
source_url: https://dev.to/quantumbreakz/idempotent-webhooks-in-nodejs-handle-every-event-once-even-when-its-delivered-twice-2a4n
date: 2026-11-18
keywords:
- knowledge-base
- event-driven-architecture
- backend-engineering
- how-to
---
# How to Make Webhook Handlers Idempotent: Atomic Claim, Release on Failure, Take Over Stale Claims

Webhook providers deliver **at least once**: if your endpoint is slow, errors, or the `200` is lost on the way back, Stripe, GitHub, Twilio and voice platforms like Vapi resend the same event — often for hours. A handler that sends an email or charges a card on every delivery will eventually do it twice. The fix is a claim-based idempotent handler: **claim the event ID in the database** via a unique constraint before doing the work, mark it done afterwards, **release the claim if the work fails** so the provider's retry can run it, and **take over claims gone stale** because a worker crashed.

![Claim-based idempotent webhook handling](howto-idempotent-webhook-handlers-nodejs.svg)

## Why the two obvious fixes don't work

- **"Have I seen this ID? Then insert it."** Two concurrent deliveries can both check, both see nothing, both proceed. Check-and-claim must be **one atomic operation**.
- **Responding `200` before doing the work.** Then a crash loses the event entirely — the provider never retries.

## Step 1 — Claim atomically with a primary key

Let the database arbitrate: the insert either creates the row (you own the event) or conflicts (someone else does). Works identically in SQLite and PostgreSQL.

```js
import { DatabaseSync } from "node:sqlite";
import { randomUUID } from "node:crypto";

const db = new DatabaseSync("webhooks.db");
db.exec(`CREATE TABLE IF NOT EXISTS webhook_events (
  event_id    TEXT PRIMARY KEY,
  status      TEXT NOT NULL CHECK (status IN ('processing', 'done')),
  claim_token TEXT NOT NULL,
  updated_at  INTEGER NOT NULL
)`);

const STALE_MS = 5 * 60_000;
const claim = db.prepare(`
  INSERT INTO webhook_events (event_id, status, claim_token, updated_at)
  VALUES (?, 'processing', ?, ?)
  ON CONFLICT (event_id) DO UPDATE SET
    claim_token = excluded.claim_token,
    updated_at = excluded.updated_at
  WHERE webhook_events.status = 'processing'
    AND webhook_events.updated_at < ?`);
const finish  = db.prepare(`UPDATE webhook_events SET status = 'done', updated_at = ?
  WHERE event_id = ? AND claim_token = ? AND status = 'processing'`);
const release = db.prepare(`DELETE FROM webhook_events
  WHERE event_id = ? AND claim_token = ? AND status = 'processing'`);

/** Returns the HTTP status to send. */
export async function handleWebhook(event, sideEffect, now = Date.now()) {
  const token = randomUUID();
  const claimed = claim.run(event.id, token, now, now - STALE_MS).changes === 1;
  if (!claimed) return 200;   // already done, or another worker holds a fresh claim
  try {
    await sideEffect(event);
    finish.run(Date.now(), event.id, token);
    return 200;
  } catch (error) {
    release.run(event.id, token);    // only the current claim owner may release it
    return 500;
  }
}
```

For an existing database created with the earlier three-column schema, add and backfill `claim_token` with an explicit migration; `CREATE TABLE IF NOT EXISTS` does not alter an existing table.

The `ON CONFLICT ... WHERE` clause covers the crash case in the same statement: a row still `processing` but untouched for five minutes means the claiming worker is presumed dead, and the new delivery takes it over with a new `claim_token`. A `done` row, or a freshly-`processing` one, is left alone and the delivery is acknowledged. `finish` and `release` also require the current token, so an old worker cannot delete or complete a newer worker's claim.

## Step 2 — Test the three behaviours (Node.js with `node:sqlite`)

```js
// Duplicate delivery: one email, not two.
let emails = 0;
const sendEmail = async () => void emails++;
assert.equal(await handleWebhook({ id: "evt_1" }, sendEmail), 200);
assert.equal(await handleWebhook({ id: "evt_1" }, sendEmail), 200);
assert.equal(emails, 1);

// A failure releases the claim, so the provider's retry runs it.
let attempts = 0;
const flaky = async () => { if (++attempts === 1) throw new Error("SMTP timeout"); };
assert.equal(await handleWebhook({ id: "evt_2" }, flaky), 500);
assert.equal(await handleWebhook({ id: "evt_2" }, flaky), 200);
assert.equal(attempts, 2);
```

Plus a stale-claim test: seed a claim older than `STALE_MS` with a different token, take it over, and verify that the old token can neither finish nor release the new claim. A fresh claim held by another worker is not taken over.

## Step 3 — Be honest about "exactly once"

The token-checked claim gives **at most one active claim owner** and prevents an old worker from finishing or releasing a newer claim. It does **not** guarantee one external side effect: the side effect can run, then the process can crash **before** `finish`; after `STALE_MS` a retry takes over and the email can go out again. Even with token checks, two workers can both have performed a side effect before either finishes. No database alone closes that gap, because the email provider is a separate system. Close it by making the **side effect itself idempotent**:

- Pass an **idempotency key** to the downstream API where supported (Stripe's `Idempotency-Key` header — derive it from the event ID so a repeat is recognised).
- When the side effect is a database change, **write the result in the same transaction** as the claim — both commit or both roll back.
- Prefer **idempotent verbs**: "set status to shipped" is safe to repeat; "increment counter" is not.

## Step 4 — Operational hygiene

- **Verify the signature first**, before claiming anything, so forged requests can't fill your table (and don't treat "it came from localhost" as authentication).
- **Respond quickly:** for slow work, claim the event, enqueue it, return `200`; a worker executes with the same claim logic.
- **Use the provider's event ID**, not a hash of the body — retries can differ in fields like delivery timestamps.
- **Delete old rows** after the provider's retry window passes.
- Same pattern applies to **message queues**: brokers redeliver too, so every consumer of a pub/sub pipeline needs a claim.

## Related

- [[../../cloud-infrastructure/llm-serving/howto-retry-llm-api-calls-backoff-jitter-fallback]] — the other side of at-least-once: the caller's retry policy that *creates* the duplicates this note handles.

## Python/SQLite inbox-and-worker variant (RSS 2026-12-27)

A second implementation separates the HTTP receiver from a background worker while preserving the same idempotency boundary:

1. Verify the provider's HMAC signature over the **raw request bytes** (`timestamp + "." + body`), enforce timestamp skew, and use a constant-time comparison. Return 403 for invalid signatures; do not log signatures or signed bodies.
2. Insert the event into an `inbox` table with `ON CONFLICT(event_id) DO NOTHING`. A unique key on the stable event ID—not the delivery-attempt ID—arbitrates concurrent retries. Scope the key by provider/account when IDs can overlap across tenants.
3. Return 204 once the inbox write commits or an existing event is found. The worker can then grant access asynchronously without making the provider retry a slow business operation.
4. Perform the business change and mark the inbox row done in one short transaction. Give the business effect its own uniqueness rule when appropriate—for example, one access grant per `order_id`—because two distinct events can still describe the same order.
5. Persist retry state in the database. The example uses exponential backoff with jitter, capped delays of 0, 2, 4, 8, and 10 seconds, five attempts, and a dead-letter state for permanent failures. Requeue only after inspecting and fixing the cause.

The tests cover eight parallel deliveries, invalid signatures, failed inbox writes, a lost HTTP response after commit, retry exhaustion, manual requeue, and a worker crash between insert and commit. SQLite WAL is suitable for processes on one host; use a shared database when workers run on multiple hosts. External email or billing calls need a transactional outbox and downstream idempotency keys because a database transaction cannot roll back those calls.

## References

- [Idempotent webhooks in Node.js: handle every event once, even when it's delivered twice — dev.to (Ali Ahmed)](https://dev.to/quantumbreakz/idempotent-webhooks-in-nodejs-handle-every-event-once-even-when-its-delivered-twice-2a4n)
- [DEV.to: a webhook handler for retries and duplicate deliveries](https://dev.to/aeza__net/a-webhook-handler-for-retries-and-duplicate-deliveries-4ek4)
- [Original article — aliahmed.si](https://aliahmed.si/blog/idempotent-webhooks-nodejs/)
- [Handling duplicate webhook events — Stripe docs](https://docs.stripe.com/webhooks#handle-duplicate-events)

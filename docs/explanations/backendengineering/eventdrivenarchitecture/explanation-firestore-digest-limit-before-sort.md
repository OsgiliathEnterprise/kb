---
title: 'Firestore Digest Bug: Limit Before Sort and Queue Backlog'
diataxis: Explanation
domain: backend-engineering
topic: event-driven-architecture
source: DEV.to Tech News
source_url: https://dev.to/nabeelbaghoor/my-daily-digest-sorts-by-best-match-after-the-database-already-picked-the-twenty-dc4
date: '2026-12-26'
keywords:
- knowledge-base
- event-driven-architecture
- backend-engineering
- explanations
---
# Firestore Digest Bug: Limit Before Sort and Queue Backlog

The source article's query fetches 20 queued deliveries and then sorts them by AI match score in JavaScript:

```js
const q = await deliveriesCol()
  .where("uid", "==", u.uid)
  .where("status", "==", "queued")
  .limit(20)
  .get();

jobs.sort((a, b) => (b.match?.score ?? -1) - (a.match?.score ?? -1));
```

## Why this does not select the best 20

`limit(20)` runs in Firestore before the JavaScript sort. With no `orderBy`, Firestore's default document-ID ordering determines which 20 rows are returned. Sorting those rows afterward only orders an arbitrary or oldest-first subset; it cannot recover higher-scoring rows outside that subset.

Rows that do not fit remain `queued`, so they can compete again the next day. If more than 20 matches arrive per day, the queue grows and the digest falls behind. There is also no freshness check when the email is sent, and paused or instant-mode users can leave old rows queued.

## Why a simple `orderBy("score", "desc")` is not enough

1. The score lives in a separate `matches` collection; Firestore cannot join it into the delivery query.
2. Equality filters plus sorting on another field require a composite index.
3. `orderBy` also filters out documents missing the field. Older rows without `score` would disappear unless every row has an explicit `score: null`.

## Safer small-queue pattern

For one user's small daily queue, read the rows and partition them in code:

```js
export function pickDigest(rows, now, { cap = 20, maxAgeMs = 48 * 3600_000 } = {}) {
  const fresh = [], expired = [];
  for (const r of rows) {
    (now - r.createdAt > maxAgeMs ? expired : fresh).push(r);
  }
  fresh.sort((a, b) =>
    (b.score ?? -1) - (a.score ?? -1) || b.createdAt - a.createdAt);
  return { send: fresh.slice(0, cap), notShown: fresh.slice(cap), expired };
}
```

Each row then has exactly one outcome: `send` becomes `sent`, `notShown` becomes `skipped`, and `expired` becomes `expired`. The author chose a 48-hour window to tolerate late digest runs. The local Node test verified sorting, partitioning, and that no row disappears between the three lists.

## References

- [DEV.to RSS article: digest sorts after the database already picked 20](https://dev.to/nabeelbaghoor/my-daily-digest-sorts-by-best-match-after-the-database-already-picked-the-twenty-dc4)
- [Firebase Firestore query data: ordering and limiting](https://firebase.google.com/docs/firestore/query-data/order-limit-data)

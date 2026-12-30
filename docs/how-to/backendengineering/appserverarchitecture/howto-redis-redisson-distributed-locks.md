---
title: 'Redis and Redisson Distributed Locks: Ownership, Expiry, and Fencing'
diataxis: How-to Guide
domain: backend-engineering
topic: app-server-architecture
source: DEV.to Tech News
source_url: https://dev.to/cratesium/two-pods-one-coupon-zero-remaining-distributed-locks-with-redis-in-spring-boot-4ifn
date: 2026-12-29
keywords:
- knowledge-base
- app-server-architecture
- backend-engineering
- how-to
---
# Redis and Redisson Distributed Locks: Ownership, Expiry, and Fencing

` synchronized` only coordinates threads inside one JVM. Across pods it cannot protect a shared promotion, inventory row, or external API call. A Redis lock can provide mutual exclusion and expiry, but safe release and stale-holder protection require additional design.

![Lock ownership, expiry, and database fencing](redis-redisson-lock-fencing.svg)

## Acquire atomically and release only the owner's lock

Use one Redis command rather than `SETNX` followed by `EXPIRE`:

```redis
SET lock:promo:42 "random-unique-token" NX PX 30000
```

The unique token distinguishes lock attempts. Unlock with a Lua script that compares the token and deletes only if it still matches; a plain `DEL` can delete another client's newly acquired lock after expiry.

With Redisson, `RLock` wraps this pattern and provides ownership checks:

```java
RLock lock = redisson.getLock("lock:promo:42");
if (!lock.tryLock(3, TimeUnit.SECONDS)) {
    throw new BusyException("Promotion is busy");
}
try {
    // work, including a transaction on another bean
} finally {
    if (lock.isHeldByCurrentThread()) {
        lock.unlock();
    }
}
```

Without an explicit lease time, Redisson's watchdog renews the lease while the client remains alive. If the pod crashes, the watchdog dies and the lock expires.

## Order the lock around the transaction

Acquire the lock **before** starting the database transaction and release it **after commit**. Releasing inside a `@Transactional` method can happen before commit, allowing the next holder to read stale state. Always release in `finally`, guarded by an ownership check, and use a bounded `tryLock` wait rather than waiting forever.

## Expiry is not perfect safety

A stopped client can miss watchdog renewals; after a pause, it may resume with a stale lock. Redis replication/failover adds another timing assumption. For money or inventory, add a database constraint or **fencing token**:

```sql
UPDATE promotion
SET remaining = remaining - 1, last_fence = :fence
WHERE id = :promotionId
  AND remaining > 0
  AND last_fence < :fence;
```

The resource rejects writes from stale lock holders. The database remains the authority for the business invariant.

## Prefer the simplest sufficient mechanism

| Need | Usually sufficient mechanism |
| --- | --- |
| Decrement one database row only while positive | Atomic conditional `UPDATE` |
| Complex read-then-write on one row | Pessimistic row lock or optimistic `@Version` |
| Only one scheduled job across pods | ShedLock with database or Redis lock provider |
| Coordinate external API calls or work across services | Redis/Redisson lock plus fencing where required |

## Checklist

- Atomic acquisition with a unique token and TTL.
- Owner-checked Lua unlock or Redisson ownership check.
- Lock outside the transaction; release after commit in `finally`.
- Bounded wait and deliberate lease/watchdog policy.
- Database constraint or fencing token for consequential writes.
- Narrow lock keys and observable lock failures/contention.

## References

- [Original DEV.to guide](https://dev.to/cratesium/two-pods-one-coupon-zero-remaining-distributed-locks-with-redis-in-spring-boot-4ifn)
- [Redisson documentation](https://redisson.org/)
- Existing KB: Raft terms as fencing tokens

---
title: 'Zero-Downtime Migrations: The Expand/Contract Discipline'
diataxis: Explanation
domain: programming
topic: databases
source: DEV.to Tech News
source_url: https://dev.to/mango7777/zero-downtime-migrations-the-expandcontract-discipline-that-keeps-prod-alive-29ec
date: 2026-12-01
keywords:
- knowledge-base
- databases
- programming
- explanations
---
# Zero-Downtime Migrations: The Expand/Contract Discipline

## Overview

Zero-downtime migration is a **discipline, not a tool**. The schema change itself is rarely the hard part — the hard part is running it while writes are still coming in, replicas are catching up, long-running transactions hold locks you didn't know about, and the deployment pipeline rolls out code that assumes the new schema already exists. A classic failure: an `ALTER TABLE ... ADD COLUMN` that runs in 11 seconds on staging takes 38 minutes on an 80M-row production table because a long transaction holds a shared lock, queuing every `INSERT` until the connection pool exhausts and the API returns 503s.

The core pattern is **Expand/Contract** — also known as *Parallel Change* (Martin Fowler's bliki) or *Branch by Abstraction*. It trades one scary migration for three boring ones. Boring is the goal.

## The Expand/Contract Pattern

Every zero-downtime schema change reduces to three phases, each an independent deployable step:

| Phase | Schema action | Code behavior |
| --- | --- | --- |
| **1. Expand** | Add the new column/table/index; old one stays | Writes both old and new; reads still use old |
| **2. Migrate** | Backfill existing rows in batches | Reads from new; writes both (safety) |
| **3. Contract** | Drop the old schema in a follow-up migration | Reads/writes only the new |

Key rules:

- **Never do one-shot renames.** A rename looks trivial but breaks prod the moment it lands if any code path still references the old name. Renames are the worst case — they must go through expand → backfill → contract too.
- **Never drop a column in the same deploy you stop writing to it.** Wait at least one deploy cycle; old code may still run on a replica or a stuck pod.
- Each phase has its own rollback plan. Migrations should be reversible in code even if you rarely roll back.

## Why DDL Locks Differ by Engine

A one-line `ALTER TABLE` is never just one operation. Always ask: *what's the lock mode, how long, and what's queuing behind it?*

| Operation | MySQL 5.7 | MySQL 8.0 (instant) | Postgres 14+ |
| --- | --- | --- | --- |
| `ADD COLUMN ... DEFAULT NULL` | Rebuilds table | Instant | No table lock |
| `ADD COLUMN ... DEFAULT 'x'` | Rebuilds table | Instant (mostly) | No table lock (no rewrite since PG 11) |
| `ADD COLUMN ... NOT NULL` | Rebuilds table | Rebuilds (sometimes) | Short lock + full scan (PG 12+ skips scan if constant default) |
| `ADD INDEX` | Online (in-place) | Online | Use `CONCURRENTLY` |
| `DROP COLUMN` | Rebuilds table | Instant | Short lock, data removed lazily |
| `CHANGE COLUMN type` | Rebuilds table | Rebuilds table | Rewrites table — plan for a long migration |

## Postgres Rules That Bite

- **Always `CREATE INDEX CONCURRENTLY`** for new indexes. The non-concurrent version takes a `ShareLock` that blocks writes.
- **Never add a `NOT NULL` column with a default in one statement on a large table.** Split it: add nullable → backfill → `SET NOT NULL`.
- **`SET NOT NULL` still scans the table** to verify no nulls (pre-PG 12 holds `AccessExclusiveLock` blocking everything). The fast path: add a `CHECK (col IS NOT NULL) NOT VALID` constraint (no scan, short lock), then `VALIDATE CONSTRAINT` concurrently (scans but doesn't block writes), then promote to `NOT NULL` in a follow-up deploy — near-instant on PG 12+.
- **Rebuild indexes with `REINDEX INDEX CONCURRENTLY`** (PG 12+). Never plain `REINDEX` on prod.
- **Column type changes almost always rewrite the table.** Use new column + backfill + rename instead.

## The Backfill: Where Migrations Go to Die

90% of migration disasters happen in the backfill. A naive single-transaction `UPDATE ... WHERE col IS NULL` works on staging but on 80M rows it holds one transaction open for an hour, bloats the WAL, blocks autovacuum, and pushes replicas minutes behind.

The production-grade backfill combines four tricks:

1. **`FOR UPDATE SKIP LOCKED`** — parallel workers never pick the same rows.
2. **A partial index** on `WHERE col IS NULL` — makes each batch's seek fast; also gives you a progress metric (remaining row count).
3. **A session advisory lock** (`pg_try_advisory_lock`) — only one backfill runs at a time.
4. **Batch size + sleep between batches** — replicas get time to catch up.

The script is **resumable**: kill it anytime and restart, it picks up where it left off (rows already updated no longer match the `IS NULL` predicate).

```python
BATCH_SIZE = 2_000
SLEEP_SECONDS = 0.1  # throttle to let replicas catch up

result = conn.execute(text(
    "UPDATE users SET email_verified_at = created_at "
    "WHERE id IN ("
    "  SELECT id FROM users "
    "  WHERE email_verified_at IS NULL "
    "  ORDER BY id LIMIT :limit FOR UPDATE SKIP LOCKED"
    ")"
), {"limit": BATCH_SIZE})
```

## Migration Tooling Trade-offs

| Tool | Language | Strengths | Weaknesses | Sweet spot |
| --- | --- | --- | --- | --- |
| Alembic | Python | Tight SQLAlchemy integration, autogenerate | Autogenerate misses data migrations | SQLAlchemy apps |
| Flyway | JVM | Simple SQL-first, mature | No data migration framework | Java/Kotlin shops |
| golang-migrate | Go | Single binary, CI-friendly | No data migration framework | Polyglot/Go shops |
| Atlas | Go | Declarative schema, plan diffing | Newer ecosystem | Modern IaC-style shops |
| Liquibase | JVM | XML/YAML/JSON, rollback support | Verbose for large schemas | Enterprise with audit needs |

The common mistake is trusting a tool's **autogenerate** output and shipping it as-is: autogenerate doesn't know about `CONCURRENTLY`, doesn't batch backfills, and doesn't understand that you wanted to expand first. You need a tool that supports raw SQL when you need it (and you will).

## Prerequisites for the Discipline

- A relational DB with clean DDL semantics (Postgres 14+ or MySQL 8.0+ recommended).
- A migration tool supporting raw SQL, not just ORM DSLs.
- The ability to ship app code in stages (feature flags, gradual rollouts, multiple deploys per day) — if you deploy once a week, zero-downtime is much harder.
- Monitoring on lock waits, replication lag, and slow queries. Without it, you're flying blind.

![Expand/Contract phases diagram](explanation-zero-downtime-migrations-expand-contract.svg)

## Key Takeaways

1. "It worked on staging" is not a migration strategy — staging row counts don't reproduce prod lock contention.
2. Expand/Contract (Parallel Change) decomposes one risky atomic change into three independently deployable, boring steps.
3. Backfills must be batched, throttled, advisory-locked, and resumable — never a single transaction.
4. Postgres's `NOT VALID` + concurrent `VALIDATE CONSTRAINT` is the fast path to `NOT NULL` on large tables.

## References

- [Zero-Downtime Migrations: The Expand/Contract Discipline That Keeps prod Alive (DEV.to, source article)](https://dev.to/mango7777/zero-downtime-migrations-the-expandcontract-discipline-that-keeps-prod-alive-29ec)
- [Martin Fowler — bliki: Parallel Change (pattern origin)](http://martinfowler.com/bliki/ParallelChange.html)
- [Ian Duvall — Zero downtime migrations w/ the Expand and Contract Pattern](https://www.ianduvall.com/blog/zero-downtime-migrations-with-expand-and-contract-pattern)

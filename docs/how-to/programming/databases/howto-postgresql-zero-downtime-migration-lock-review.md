---
title: How to Review a PostgreSQL Migration for Lock-Induced Outages in 20 Minutes
diataxis: How-to Guide
domain: programming
topic: databases
source: DEV.to Tech News
source_url: https://dev.to/yamenebrahim/what-a-postgresql-migration-review-actually-contains-and-how-to-do-most-of-it-yourself-in-20-2p1a
date: 2026-12-19
keywords:
- knowledge-base
- databases
- programming
- how-to
---
# How to Review a PostgreSQL Migration for Lock-Induced Outages in 20 Minutes

Most of a PostgreSQL migration review is **mechanical**: enumerate every statement, look up the lock it actually takes (not the one you assume), and split long row-touching work out of short locks. The author's claim — backed by the lock matrix below — is that the migration *author* should do this pass themselves before paying anyone, because only they know what the migration is meant to do. See the companion diagram [postgres-migration-lock-review-flow.excalidraw](postgres-migration-lock-review-flow.svg).

## Step 1 — Write down every statement and the lock it takes

The four statements that cause almost all production incidents:

| Statement | Lock | Blocks |
|---|---|---|
| `ALTER TABLE ... ADD COLUMN ... DEFAULT <constant>` | `ACCESS EXCLUSIVE` | reads + writes briefly; full table rewrite on PG ≤ 10 |
| `ALTER TABLE ... ALTER COLUMN ... SET NOT NULL` | `ACCESS EXCLUSIVE` | reads + writes for a full scan before PG 12 (or when no valid check exists) |
| `CREATE INDEX` (without `CONCURRENTLY`) | `SHARE` | **writes for the whole build** |
| `ALTER TABLE ... ADD CONSTRAINT ... FOREIGN KEY` (without `NOT VALID`) | `SHARE ROW EXCLUSIVE` on both tables | writes on both tables while validating |

Anything not in a table like this: consult the manual's explicit-locking chapter. `ALTER TABLE` subcommands hold `ACCESS EXCLUSIVE` **unless the docs explicitly note otherwise**; `VALIDATE CONSTRAINT` is documented to take only `SHARE UPDATE EXCLUSIVE`. Guessing the lock matrix is how people ship an outage.

## Step 2 — Find statements that touch every row

A lock held for a **catalog write** is harmless; a lock held for a **scan or rewrite** is not. The usual row-touchers: a non-binary-coercible type change, `SET NOT NULL` without a validated check, `VACUUM FULL`, `CLUSTER`, a non-concurrent index build, and any `UPDATE` that fills a column.

## Step 3 — Split the long work out of the short lock

Almost every dangerous statement has a two-step form: a short lock that records intent, then a long step that does the work under a weaker lock.

```sql
-- SET NOT NULL without a long ACCESS EXCLUSIVE scan:
ALTER TABLE t ADD CONSTRAINT t_col_not_null CHECK (col IS NOT NULL) NOT VALID;
ALTER TABLE t VALIDATE CONSTRAINT t_col_not_null;   -- SHARE UPDATE EXCLUSIVE only
ALTER TABLE t ALTER COLUMN col SET NOT NULL;         -- fast: valid check already proves it
ALTER TABLE t DROP CONSTRAINT t_col_not_null;

-- Foreign key without blocking writes on both tables:
ALTER TABLE child  ADD CONSTRAINT fk FOREIGN KEY (parent_id) REFERENCES parent(id) NOT VALID;
ALTER TABLE child  VALIDATE CONSTRAINT fk;

-- Index: (cannot run inside a transaction block; leaves an INVALID index on failure)
CREATE INDEX CONCURRENTLY idx_name ON t (col);

-- Backfill: batched loop OUTSIDE the DDL transaction, e.g.
-- UPDATE t SET col = x WHERE id BETWEEN :a AND :b AND col IS NULL;  -- repeated with small ranges
```

If a statement has **no** two-step form on your version, the honest answer is a maintenance window — decided before the deploy, not during it.

## Step 4 — Bound the wait

A waiting DDL statement queues everything that arrives *after* it: a failed migration is a deploy problem, a *waiting* one is an outage. Put this in the **same transaction** as the DDL and retry on failure:

```sql
SET lock_timeout = '2s';
```

## Step 5 — Check the version

The same SQL behaves differently across majors, and the differences are exactly the ones that matter:

| Version | Behaviour change |
|---|---|
| PG 11 | `ADD COLUMN ... DEFAULT <constant>` stopped rewriting the table |
| PG 12 | `SET NOT NULL` can skip its scan when a valid `CHECK` exists; `ALTER TYPE ... ADD VALUE` became transactional; `REINDEX CONCURRENTLY` arrived |
| PG 18 | a not-null constraint itself can be added `NOT VALID` |

Read the manual page **for your version**, not the current one.

## The part that is not mechanical

Steps 1–5 produce a list; they do not produce judgement, because the author already believes the migration is fine — and that belief is what is under review. A second reader adds: pattern recognition of the failure mode, the **execution order** of statements (where most residual risk lives), and written documentation for the next person who touches the table.

## Related notes

- [explanation-zero-downtime-migrations-expand-contract.md](../../../explanations/programming/databases/explanation-zero-downtime-migrations-expand-contract.md) — the expand/contract workflow this review checklist operationalises
- [example-postgres-advisory-lock-booking-capacity.md](../../../examples/programming/databases/example-postgres-advisory-lock-booking-capacity.md) — advisory locks for capacity accounting

## References

- [What a PostgreSQL migration review actually contains — DEV.to (Yamen Ebrahim)](https://dev.to/yamenebrahim/what-a-postgresql-migration-review-actually-contains-and-how-to-do-most-of-it-yourself-in-20-2p1a)
- [PostgreSQL docs: ALTER TABLE (lock levels per subcommand)](https://www.postgresql.org/docs/current/sql-altertable.html)
- [PostgreSQL docs: Explicit Locking (lock matrix)](https://www.postgresql.org/docs/current/explicit-locking.html)
- [Citus Data: When Postgres blocks — 7 tips for dealing with locks](https://www.citusdata.com/blog/2018-02-22-seven-tips-for-handling-lock-contention/)

---
title: 'Why tiket.com Replaced Postgres with ScyllaDB: Dead-Tuple Meltdowns, Upsert
  Semantics, and a Dual-Write Migration'
diataxis: Explanation
domain: programming
topic: databases
source: TheNewStack
source_url: https://thenewstack.io/tiket-postgres-scylladb-migration/
date: 2026-12-16
keywords:
- knowledge-base
- databases
- programming
- explanations
---
# Why tiket.com Replaced Postgres with ScyllaDB: Dead-Tuple Meltdowns, Upsert Semantics, and a Dual-Write Migration

> **Disclosure**: this article is sponsored content from ScyllaDB (written by ScyllaDB's senior director of content strategy). The engineering narrative comes from tiket.com's Engineering Manager (Abdurohman), Monster Scale Summit talk. Numbers are vendor-reported, but the failure-mode analysis and migration procedure are transferable regardless of the database you pick.

Indonesia's largest online travel agency ran its supplier-update pipeline (room availability/pricing streamed from partners — one hotel configures per-room, per-rate-plan, per-day, up to 365+ days ahead) on Postgres until it hit: **millions of rows/min ingested, 2.7B+ rows, periodic 4-hour write delays, and two full outages in one week (15+ hours total downtime)**. See diagram: [tiket-postgres-scylladb-migration.excalidraw](tiket-postgres-scylladb-migration.svg)

## Root cause: autovacuum losing the dead-tuple race

A bloated table accumulated **over 3B dead tuples**: rapid supplier UPDATEs combined with a cleanup script deleting 1M+ old rows/day — autovacuum could not keep up, and the table melted down. Write delays caused real business damage: two travelers booking the same last room because a supplier update hadn't landed.

### The Postgres optimization ladder (and where it stopped)

| Attempt | Outcome |
|---|---|
| Scale up hardware | Worked temporarily; issue resurfaced with growth; write perf didn't scale proportionally; cost/machine limits |
| Query + index tuning, Postgres parameter tuning | Partial gains |
| Denormalize tables to reduce joins | Partial gains |
| Upgrade Postgres 9.6 → 12 | Partial gains |
| **Redis-based CDC** to filter redundant supplier updates + **Kafka priority queueing** (short check-in lead times, top-selling hotels) | Helped, but needed a large Redis; complexity cost |
| **Monthly table partitioning** — drop a past month's partition instead of deleting millions of rows | Prevented the bloat-driven downtime; still not enough for stable scale |

Key transferable lesson: partitioning + drop-partition is the right answer for *time-bounded bulk deletes* on Postgres; the remaining problem was sustained write throughput, which tuning cannot fix.

## Choosing the target

Evaluating Cassandra, DynamoDB, Aerospike, Elasticsearch, Spanner; leaning Cassandra — until reading **Discord's engineering blog on moving from Cassandra to ScyllaDB** changed their mind. Benchmarks consistently favored ScyllaDB; risk factors acknowledged (younger technology, smaller community).

**Benchmark (extreme load):** 257X higher write throughput, 25X lower write latency, 16X higher read throughput, 14X lower read latency — rerun multiple times because the numbers looked wrong.

**Production (same traffic on both):**

- Write latency: Postgres 100–150 ms rising to peak **445 ms** vs ScyllaDB **7–9 ms** (peak 29 ms) ≈ **30X**
- Read latency: Postgres avg 242 ms vs ScyllaDB avg **19.9 ms** ≈ 12X (reads were already OK via replicas — bonus)
- Write delay (supplier update ingestion): Postgres peaking **1.51 h** vs ScyllaDB **under 20 s** ≈ **200X**
- Infra cost down **60–70%** — ScyllaDB sustains **>90% disk utilization** safely, where Postgres was kept under 70% for stability
- Removed the Redis CDC + Kafka priority-queue workarounds entirely; scale-out is add-a-node with **no downtime** (Postgres scale-ups required midnight windows with revenue loss); no more daily autovacuum/dead-tuple monitoring

## The decisive semantic: upsert with per-column last-write-wins

Suppliers send updates *without knowing whether a row exists*. On Postgres the app had to **read the row first** to choose insert vs update — slowing writes and creating **race conditions that broke update ordering**; even `INSERT ... ON CONFLICT DO UPDATE` still reads first. ScyllaDB treats **every write as an upsert with a per-column timestamp**, keeping the latest value per column when versions merge. Suppliers can send **partial updates** (price only, availability only, restrictions only) and the system writes whatever arrives — no read-before-write. If your workload is "high-frequency partial row updates from many producers", this access pattern, not raw throughput, is the real differentiator.

Also relevant: the data model was re-shaped for the **query-first modeling** approach recommended for ScyllaDB/Cassandra (model tables around access patterns, not entities).

## Migration procedure (dual-write)

1. **Dual-write** from the core service to both Postgres and ScyllaDB — no customer disruption.
2. Validate ScyllaDB writes, then run a **backfill script for pre-existing data (~20 hours)**.
3. Run a **comparison script**; on each discrepancy, find the root cause — fix code, or re-dump data for the affected hotels and re-compare — until the **match rate exceeded ~99%**.
4. **Gradually shift read traffic** to ScyllaDB.

## When this pattern fits / doesn't

Fits: append/partial-update-heavy ingestion at millions of rows/min, time-bounded data with bulk expiry, key-value/pattern access, linear write scaling, tolerance for eventual/NoSQL semantics and query-first denormalization.
Doesn't fit: heavy ad-hoc SQL, cross-row transactions, mature relational modeling — the team's own advice: *"the starting point should never be picking the best technology in the market, but understanding the use case, the workload, the behavior, and the needs of the system first."*

## Related in this KB

- [[explanation-scylladb-tiny-data-red-canary]] — another ScyllaDB workload case (tiny telemetry vs S3)
- [[example-postgres-advisory-lock-booking-capacity]] — Postgres-side concurrency in booking systems
- [[explanation-blobasaur-sqlite-sharded-blob-storage]] — matching storage engine to workload shape

## References

- The New Stack: [200X lower write delays: Why tiket.com replaced Postgres with ScyllaDB](https://thenewstack.io/tiket-postgres-scylladb-migration/)
- Discord engineering: [How Discord stores trillions of messages](https://discord.com/blog/how-discord-stores-trillions-of-messages)
- ScyllaDB on Postgres→ScyllaDB migrations at scale: [ScyllaDB blog](https://www.scylladb.com/)

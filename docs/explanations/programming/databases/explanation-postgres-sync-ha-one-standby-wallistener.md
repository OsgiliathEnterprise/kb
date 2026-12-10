---
title: 'Zero-RPO Postgres HA with One Standby: The WalListener Pattern'
diataxis: Explanation
domain: programming
topic: databases
source: HackerNews
source_url: https://clickhouse.com/blog/why-postgres-synchronous-replication-doesnt-have-to-cost-3x
date: 2026-12-10
keywords:
- knowledge-base
- databases
- programming
- explanations
---
# Zero-RPO Postgres HA with One Standby: The WalListener Pattern

Cross-AZ, zero-data-loss (RPO = 0) PostgreSQL normally means **three full servers**: a primary plus two standbys, so a commit is durable once a quorum (2 of 3) has fsynced the WAL. ClickHouse Managed Postgres (public beta Dec 2026, AWS + GCP) shows the second standby is overkill: you can replace it with a **WalListener** — a lightweight container (~1/16 of the primary's vCPUs, capped at 2 vCPUs) that only receives the WAL stream and fsyncs it before acknowledging a commit. Result: the same durability and availability guarantees at roughly two-thirds the compute cost, while keeping sub-millisecond commits on locally attached NVMe.

## Why two standbys became the default

- With **one standby**, a standby failure or network partition forces a partition decision: block writes (lose availability) or acknowledge on one node only (risk durability/consistency).
- With **two standbys** across failure domains, commits require 2-of-3 durable WAL writes: one failure never blocks writes, and at least one standby always holds every acknowledged commit for promotion.
- Two standbys also improve synchronous-replication latency and throughput (see PostgresBench reference below).
- Costs: a third full Postgres server, plus the need to allocate capacity in three AZs — painful in capacity-short regions.

## The key insight: not all standby work is equal

A full standby does three things:

1. **Persists WAL** and acknowledges it to the primary (durability).
2. **Replays changes** and materializes all database objects.
3. **Stays promotion-ready** as a failover primary.

Only (1) is needed for the commit-acknowledgement quorum. Items (2) and (3) exist to cover the extremely unlikely scenario of *two* failure domains failing at once. So: keep **one hot standby** doing full Postgres work, and let a **WAL-persistence-only** component cover the rest of the durability guarantee.

This separation is not new:

- PostgreSQL has shipped `pg_receivewal --synchronous` (as `pg_receivexlog` before PG 10) since **PostgreSQL 9.5**, explicitly designed for durability improvements. Independently verified against the official 9.5 `pg_receivexlog` man page — `--synchronous` flushes WAL in real time instead of only on segment close, and is required when the client is configured as a `synchronous_standby_names` member.
- Shared-storage offerings (Amazon Aurora, Databricks Lakebase, Azure HorizonDB) already separate WAL persistence from the rest of the database work and replicate it across failure domains.

What WalListener adds: the pattern applied to **locally attached NVMe** Postgres (no shared storage), keeping sub-millisecond commit latency instead of paying cloud-disk round trips.

## Architecture

![Primary, one hot standby and WalListener: commit is acknowledged once either acker fsyncs the WAL](explanation-postgres-sync-ha-one-standby-wallistener.svg)

- WAL segments are persisted on the listener's container drive on **locally attached NVMe** — commit latency/throughput stay under 1 ms even when the standby is degraded.
- WalListener can run on isolated VMs or via a **Kubernetes operator**. ClickHouse chose the operator because it:
  1. keeps costs low for price-sensitive single-standby HA,
  2. can **dynamically place listeners in an AZ different from primary and standby** (if a replacement standby lands in the listener's AZ, the operator moves the listener),
  3. enforces isolation with resource guarantees/limits based on server size.

## Fault tolerance: two-acker vs sole-acker mode

**Normal operation — two-acker mode:** standby and WalListener both receive the WAL stream; the primary confirms a commit as soon as **either** acknowledges.

| Failure | Behaviour |
| --- | --- |
| Standby network blip | WalListener switches to **sole-acker mode**: stops batching fsyncs and acks each WAL record as soon as it is on disk (keeps commits sub-ms). The K8s operator holds off node drains, cluster upgrades and listener upgrades while in solo-acker mode. |
| Standby recovers | Catches up with the primary on its own (no external control plane involved); listener returns to two-acker mode. |
| Primary fails, standby **ahead of** WalListener | Standby already has every acknowledged commit → promoted immediately; nothing to upload. Listener reconnects to the new primary in sole-acker mode until a new standby is up. |
| Primary fails, standby **behind** | WalListener uploads accumulated WAL segments to the archive; failover machinery replays them on the standby before promotion — no acknowledged commit lost. |
| Standby never recovers | WalListener stays in sole-acker mode until a new standby comes up. |
| Primary fails with **no hot standby ready** | Downtime while a new primary comes up, but WalListener still uploads the failed primary's WAL so recovery includes the latest acknowledged transactions. |

## When to still choose two standbys

Two standbys remain the recommendation for business-critical workloads: a hot standby is immediately ready when one fails, and you stay protected during a prolonged zone outage when provisioning replacements is slow. Single-standby HA trades that "always a second hot standby" property for cost — the durability guarantee (zero RPO) is unchanged.

Compare with async HA, which confirms a commit *before* the standby has received it: fast commits, but the most recent transactions may be lost on failover.

## Decision guide

- **Must have zero RPO + lowest cost + NVMe speed** → one standby + WalListener-style thin acker.
- **Must survive a full AZ outage with instant failover** → two standbys.
- **Can tolerate small RPO** → async replication.
- DIY equivalent: `synchronous_standby_names` with a quorum spec, plus a `pg_receivewal --synchronous` host as the second acker (no promotion capability, so combine with a fast standby rebuild path).

## Related notes

- How to choose between sync, async and quorum replication
- [Postgres isn't slow, your storage is — NVMe vs EBS](explanation-postgresql-local-nvme-storage-latency.md)

## References

- [Why Postgres synchronous replication doesn't have to cost 3x — ClickHouse blog](https://clickhouse.com/blog/why-postgres-synchronous-replication-doesnt-have-to-cost-3x) (Andrey Chudnovskiy & Gülçin Yıldırım Jelínek, 2026-12-09)
- [PostgreSQL 9.5 docs: pg_receivexlog (--synchronous)](https://www.postgresql.org/docs/9.5/app-pgreceivexlog.html)
- [pg_receivewal docs (current)](https://www.postgresql.org/docs/current/app-pgreceivewal.html)
- [PostgresBench: Measuring the impact of High Availability on Managed Postgres performance](https://clickhouse.com/blog/postgresbench-ha)
- [PostgreSQL docs: Continuous Archiving and Point-In-Time Recovery](https://www.postgresql.org/docs/current/continuous-archiving.html)
- [pg_receivewal WAL archiving tutorial](https://www.scalingpostgres.com/tutorials/postgresql-wal-archiving-pg-receivewal/)

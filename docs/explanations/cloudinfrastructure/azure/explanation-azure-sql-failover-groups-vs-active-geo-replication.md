---
title: 'Azure SQL DR: Failover Groups vs Active Geo-Replication — Endpoints, RPO/RTO,
  and Failover Policies'
diataxis: Explanation
domain: cloud-infrastructure
topic: azure
source: DEV.to Tech News
source_url: https://dev.to/lingamsuyambu/azure-sql-failover-groups-vs-active-geo-replication-disaster-recovery-compared-42gc
date: 2026-12-16
keywords:
- knowledge-base
- azure
- cloud-infrastructure
- explanations
---
# Azure SQL DR: Failover Groups vs Active Geo-Replication — Endpoints, RPO/RTO, and Failover Policies

Azure SQL Database keeps databases highly available *inside* a region. For **cross-region disaster recovery** there are two closely related features: **active geo-replication** (per-database replication primitive) and **failover groups** (a declarative management abstraction on top of it). Both keep a continuously updated, readable secondary in another region; they differ in scope, endpoints, and how failover is orchestrated.

![Failover group topology with stable listener endpoints](azure-sql-failover-group-topology.svg)

## Active geo-replication (per database)

- Works **per database**; up to **four secondaries** per primary; secondaries are readable (reporting offload), and can even live in the *same* region.
- Failover is manual, one database at a time.
- After failover the secondary has a **different server name** — application connection strings must change.

```sql
-- Run on the primary server's master database
ALTER DATABASE [SalesDb]
ADD SECONDARY ON SERVER [sales-sql-westeurope]
WITH (ALLOW_CONNECTIONS = ALL);
```

## Failover groups (application-level DR)

A failover group is a named group of databases on one logical server that fails over **as a unit** to a partner server in another region. It adds:

- **Stable listener endpoints** that move with the primary via DNS, so connection strings never change:
  - Read-write: `<fog-name>.database.windows.net`
  - Read-only: `<fog-name>.secondary.database.windows.net`
- **Failover policy** (per ARM: `failoverPolicy: Manual | Automatic`):
  - **Customer-managed (`Manual`, recommended)** — you trigger failover when an outage affects your databases.
  - **Microsoft-managed (`Automatic`)** — Microsoft force-fails over *all* failover groups in a region during a widespread regional outage, only after a **grace period that cannot be set below one hour** (`GracePeriodWithDataLossHours` / `failoverWithDataLossGracePeriodMinutes`). Only choose it if the app tolerates ≥1 h downtime and uncontrolled data loss — it "might only execute in extreme circumstances" and fails over zone-redundant databases too.
- **Managed Instance support** — failover groups are the *only* cross-region option for Azure SQL MI (one group per instance pair, containing all user DBs).

```
Server=tcp:sales-fog.database.windows.net,1433;Database=SalesDb;
Authentication=Active Directory Default;Encrypt=True;
```

```bash
az sql failover-group create --name sales-fog \
  --server sales-sql-weu --partner-server sales-sql-neu \
  --resource-group rg-sales --add-db SalesDb \
  --failover-policy Manual --grace-period 1
```

## Side-by-side

| | Active geo-replication | Failover groups |
| --- | --- | --- |
| Scope | Single database | Group of databases fails over together |
| Secondaries | Up to 4 per primary | One secondary server per group |
| Connection endpoint | Changes after failover | **Stable** read-write + read-only listeners |
| Same-region secondary | Yes | No (secondary must be in a different region) |
| Managed Instance | Not supported | Supported |
| Best for | Read scale-out, fine-grained per-DB control | Application-level DR with minimal config changes |

## RPO / RTO semantics

Both replicate **asynchronously**; under normal load the secondary is seconds behind (`designing-cloud-solutions-for-disaster-recovery` documents a read-write access RPO target of &lt;5 s for active-passive geo deployment).

| Option | RTO (downtime) | RPO (data loss) |
| --- | --- | --- |
| Zone-redundant HA (in-region) | typically &lt; 30 s | 0 |
| DR via failover group (customer-managed) or geo-replication | typically &lt; 60 s | ≥ 0 — unreplicated transactions at failure time |
| Geo-restore (from geo-replicated backups) | minutes–hours | minutes–hours (backup age) |

Key distinction:

- **Planned failover** (DR drills, region relocation, failback): synchronizes fully first → **no data loss**; requires the primary to be reachable.
- **Forced failover** (primary unreachable): switches immediately → **possible data loss**; the old primary auto-rejoins as secondary once healthy, then you fail back with a planned failover.

## Gotchas that catch teams out

1. **Logins and users** — contained DB users and Entra ID users travel with the database; traditional SQL logins live in the logical server's `master` and must exist **on both servers with matching SIDs** (copy with `sid=` option).
2. **Firewall rules / private endpoints** — server-level rules must be configured in both regions.
3. **The app tier** — database failover is pointless if the web tier, DNS, storage, and dependent services can't run in the second region; design the whole service to the same RTO.
4. **Secondary sizing** — size the secondary like the primary (also a hard requirement for Microsoft-managed failover: identical service/compute tier/size).
5. **No drills** — run a planned failover at least twice a year and measure end-to-end application recovery time.
6. **DNS TTL** — effective failover time includes failure detection + DNS TTL propagation for listeners.

## Decision rule

**Default to failover groups** for production apps: stable endpoints, group-consistent failover, MI support, and customer-managed policy keeps you in control of *when* to switch. Use plain active geo-replication when you need **more than one readable secondary** for global read scale-out or very fine-grained per-database control. Standby-only secondaries (no read workload) may be free of license cost under some purchasing models — check current Azure terms; this can roughly halve DR cost.

## References

- [Original article: Azure SQL Failover Groups vs Active Geo-Replication (DEV.to)](https://dev.to/lingamsuyambu/azure-sql-failover-groups-vs-active-geo-replication-disaster-recovery-compared-42gc) — *AI-assisted-drafted vendor blog; every RPO/RTO figure in this note was instead verified directly against the Microsoft Learn pages below.*
- [Microsoft Learn: Failover groups overview & best practices](https://learn.microsoft.com/en-us/azure/azure-sql/database/failover-group-sql-db)
- [Microsoft Learn: Azure SQL business continuity — RTO/RTO comparison table](https://learn.microsoft.com/en-us/azure/azure-sql/database/business-continuity-high-availability-disaster-recover-hadr-overview)
- [Microsoft Learn: Designing cloud solutions for disaster recovery](https://learn.microsoft.com/en-us/azure/azure-sql/database/designing-cloud-solutions-for-disaster-recovery)
- [Azure CLI reference: az sql failover-group](https://learn.microsoft.com/en-us/cli/azure/sql/failover-group)

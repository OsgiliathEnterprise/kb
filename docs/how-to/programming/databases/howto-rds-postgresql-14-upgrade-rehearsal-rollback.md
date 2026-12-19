---
title: 'RDS PostgreSQL 14 Upgrade Rehearsal: Testing What the Rollback Window Eats'
diataxis: How-to Guide
domain: programming
topic: databases
source: DEV.to Tech News
source_url: https://dev.to/odelll_dotson/an-rds-postgresql-14-upgrade-rehearsal-checklist-9bp
date: 2026-12-19
keywords:
- knowledge-base
- databases
- programming
- how-to
---
# RDS PostgreSQL 14 Upgrade Rehearsal: Testing What the Rollback Window Eats

An Amazon RDS for PostgreSQL **14** upgrade is the right moment to *test what happens to writes accepted after the rollback snapshot* — not just that the upgrade works. Plain support deadlines make this urgent: **standard support ends 28 February 2027**, and **RDS Extended Support year-one pricing starts 1 March 2027** (~$0.200 per vCPU-hour in us-east-1). Note that older minors already lapsed earlier (14.18/14.19 left standard support 31 Oct 2026). Check the [AWS RDS PostgreSQL release calendar](https://docs.aws.amazon.com/AmazonRDS/latest/PostgreSQLReleaseNotes/postgresql-release-calendar.html) before setting your change window.

## Why rehearse the *rollback*, not just the upgrade

The dangerous interval is between the pre-upgrade snapshot and cutover acceptance: writes committed on the upgraded instance during that window **do not exist in the snapshot**. If you roll back, they are silently gone — including updates and cancellations, not just inserts. The published rehearsal (Ironlined, on AWS Builder Center) made this concrete with synthetic Single-AZ data:

- Start: PostgreSQL **14.25** with two orders totaling **USD 32.99** → snapshot taken.
- Upgrade to **17.12**; rehearsal commits a third order of **USD 5.49** (instance now shows 3 orders, USD 38.48).
- Restore of the *original snapshot* on a separate endpoint: only the two original orders — **the $5.49 order that was successfully accepted is missing.** That is the failure mode your runbook must handle.

## Before you start

- Confirm exact **source and target versions** and the supported upgrade path **for your Region**; check **extension compatibility** and **parameter groups**.
- **Restore the snapshot to an isolated instance** and test login and representative queries on the exact restored endpoint (proves the snapshot is usable before you depend on it).
- **Disable payment, fulfillment and notification integrations** during the rehearsal; use synthetic records for transactions.
- Assign people: who can **stop writes**, who will **identify every accepted write after the snapshot**, and who **signs off before reopening traffic**.

## The rollback-vs-accepted-writes test (5 steps)

1. Seed **two known records**, take the snapshot, and write down exactly what you expect to find.
2. After upgrading the rehearsal instance, confirm both records and **commit a third**; verify the commit **from a separate connection** (not the session that wrote it).
3. **Restore the original snapshot to a different endpoint.** Inspect what is present *before* any replay; record which accepted changes are missing — including updates and cancellations, not only new rows.
4. **Replay only records you can account for.** Try submitting a duplicate in isolation: in the rehearsal, a **unique order key** (DB constraint) prevented a duplicate row. Verify downstream **webhooks, payment events and fulfillment separately** — replayed rows can re-trigger side effects even when the row itself dedupes.
5. Before reopening writes, **compare record identifiers, states and amounts** and verify that **exactly one database can accept new work**. If you cannot account for a change, **keep the rehearsal on hold** — do not "mostly" resume.

## Scope caveats

The published rehearsal covers **one small Single-AZ instance without replicas**. Read replicas, Multi-AZ failover, cross-region DR copies and your application's own retry/idempotency behaviour each add accepted-write locations that the snapshot does not cover — test your own topology, application and recovery path before a production cutover.

## References

- Original article: [An RDS PostgreSQL 14 upgrade rehearsal checklist (DEV.to, 2026-12-19)](https://dev.to/odelll_dotson/an-rds-postgresql-14-upgrade-rehearsal-checklist-9bp)
- Full rehearsal walkthrough: [The $5.49 order missing from our RDS rollback test (AWS Builder Center)](https://builder.aws.com/content/3NcoAGWZlkx5Y2fhtsOLd9IDZm8/the-dollar549-order-missing-from-our-rds-rollback-test)
- Support dates: [Amazon RDS for PostgreSQL release calendar (AWS Docs)](https://docs.aws.amazon.com/AmazonRDS/latest/PostgreSQLReleaseNotes/postgresql-release-calendar.html)

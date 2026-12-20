---
title: 'Backup Recovery Verification Drill: Ledger Reconciliation Beats a Green integrity_check'
diataxis: Example
domain: cloud-infrastructure
topic: incident-response
source: DEV.to Tech News
source_url: https://dev.to/barbarhan/last-sleigh-a-green-sqlite-check-would-have-cost-us-10-orders-2mp5
date: 2026-12-20
keywords:
- knowledge-base
- incident-response
- cloud-infrastructure
- examples
---
# Backup Recovery Verification Drill: Ledger Reconciliation Beats a Green integrity_check

The scenario that makes the point: it's the evening of the incident. The payment
processor holds 125 receipts. The 21:00 backup is corrupt; the 20:00 backup
**passes SQLite's integrity check**. Would you restore it? Going back one more
hour (19:00) recovers ten more paid orders.

**Lesson: `PRAGMA integrity_check` tells you the database is structurally
sound. It cannot tell you whether a customer who paid still has an order.**
Recovery-point selection must be driven by reconciliation against an external
ledger, not by a green structural check.

## The working pattern (Last Sleigh drill)

The "Last Sleigh" drill gives an agent four synthetic backups and a separate
payment ledger. It must pick a recovery point, prove the copy is usable, and
tell the next human exactly what's missing — without touching production or
charging anyone.

Step 1 — scan all candidates against the ledger, comparing **both order IDs and
amounts in cents**:

```
$ ./sleigh scan
21:00  REJECT   unreadable snapshot
20:00  SQL OK   110/125 payments matched
19:00  SQL OK   120/125 payments matched
18:00  SQL OK   100/125 payments matched
```

Step 2 — restore only to scratch space, with an independent recomputation:

```
$ ./sleigh restore 19
```

The restore tool **independently recomputes the best match and refuses a worse
choice** (trying `./sleigh restore 20` after scanning must be rejected — newer
but less complete). It creates a new file, reopens it, and checks rows and the
**SHA-256 digest** against the selected source.

Step 3 — hand off with an explicit exception list, not a green checkmark:

> 120 verified orders. Reconcile receipts 121-125 manually. **Don't replay
> payments.**

## Testing the sandbox boundary, not just the outcome

The second half of the drill asks: *could the recovery process damage the
vault it was supposed to rescue?*

- A deliberately writable marker file sits next to the vault. Under plain
  Docker, the `sandbox` user writes it — drill fails. Under NVIDIA OpenShell
  with a Landlock-enforced policy (read-only `/opt`, 12 rules applied, 0
  skipped), the same UID can read the vault and write recovered output to
  `/tmp`, but opening the marker for writing **fails**.
- The denied write tests the **boundary**; before/after **hashes of all source
  files** (four backups, ledger, marker) test the **outcome**. Both are needed.

Working setup noted by the author: Docker CE 29.10.2 + OpenShell 0.1.12 on
Debian 13; Snap Docker's AppArmor policy and stock Docker 26 both blocked the
supervisor earlier.

## Applicability and limits

Valid under: closed SQLite files, no outstanding WAL, trusted ledger ordered
consecutively. A real system must also account for refunds, partial captures,
and other exceptions before trusting the matching rule.

The generalizable recipe for any backup restore, SQLite or not:

1. Structural check (`integrity_check`) is necessary, never sufficient.
2. Reconcile against an **independent** source of truth (IDs **and** amounts).
3. Restore to scratch; recompute the best candidate in the restore tool and
   refuse worse choices.
4. Verify digest (SHA-256) + row counts of the restored copy against source.
5. Prove the drill cannot mutate the source: hash sources before/after, and
   place a canary write target the recovery user must not be able to open.
6. Handoff = verified count + explicit exception list + "do not replay" rules.

## References

- Original article: [Last Sleigh: A green SQLite check would have cost us 10 orders](https://dev.to/barbarhan/last-sleigh-a-green-sqlite-check-would-have-cost-us-10-orders-2mp5)
- Code, skill and policy: [barbarhan/last-sleigh](https://github.com/barbarhan/last-sleigh)
- Policy adapted from: [NVIDIA OpenShell Jupyter sandbox example](https://github.com/ai-openshell/openshell/blob/v0.1.13/examples/jupyter-sandbox/policy.yaml)
- Related: [[example-agent-durable-execution-sqlite-wal]], [[howto-s3-exfiltration-incident-response]]

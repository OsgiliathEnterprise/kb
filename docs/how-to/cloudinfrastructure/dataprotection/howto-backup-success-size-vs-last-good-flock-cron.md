---
title: 'Backup Success Is Size-vs-Last-Good, Not Non-Empty: flock Cron Jobs and Verified
  Re-baselining'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: data-protection
source: DEV.to Tech News
source_url: https://dev.to/ameenusman/non-empty-is-not-a-healthy-backup-32fh
date: 2026-12-14
keywords:
- knowledge-base
- data-protection
- cloud-infrastructure
- how-to
---
# Backup Success Is Size-vs-Last-Good, Not Non-Empty: flock Cron Jobs and Verified Re-baselining

A backup job that exits 0 and produces a non-empty file is **not** a healthy backup.
Overnight dumps that shrink to a fraction of their normal size usually mean a query hit a
permission error, truncated early, or wrote a partial export — then still exited 0 because
nobody compared sizes. The success check must include a **comparison against the last-good
dump**, not just "size > 0".

## Step 1 — Layer the success checks (each catches what the previous misses)

| Check | Catches | Misses alone |
| --- | --- | --- |
| File exists | Missing path | Empty / half dump |
| Size > 0 (or a tiny static floor) | Perfect empty | 90% shrink |
| Size vs last-good (or a band) | Sudden collapse / blow-up | Intentional purge without a note |
| Cheap format / header smoke test | Truncated garbage | Logical incompleteness |

No single check is sufficient: "size > 0" is the classic false-confidence check that a
90%-shrunken partial dump passes.

## Step 2 — Write `last-success` atomically, only after the comparison passes

- Write the **last-success** marker *only after* both the size-vs-last-good comparison and
  the format/header smoke test pass.
- Move **last-good** (the reference size) in the same step as the last-success marker —
  or not at all. Never leave a window where the timestamp looks fresh but the reference
  size is still yesterday's.
- Alert on **last-success age** rather than on cron exit code.

## Step 3 — Run the job under flock so overlapping runs cannot corrupt the baseline

```cron
*/5 * * * * /usr/bin/flock -n /tmp/backup.lock /opt/app/bin/backup.sh >> /var/log/backup-cron.log 2>&1
```

- `flock -n` fails fast instead of stacking runs if a previous dump is still going.
- **Log lock skips** for forensics — repeated skips are themselves an alert signal.

## Step 4 — Re-baseline explicitly; never let drift earn a new baseline

A legitimate table purge that halves the dump should **not** automatically "earn" a new
baseline by sitting under the band for a few quiet nights — that is slow-erosion failure
with better manners. Use an explicit re-baseline procedure instead:

1. Confirm expected tables / row counts.
2. Log a note or ticket ID explaining the change.
3. Then allow **one verified run** to set the new last-good.

"N verified runs below band" is a *candidate signal to investigate* — not an automatic
write of a new baseline.

## Honest limits

This pattern governs the cron wrapper and comparison logic only. Artifact size bands and
re-baselining policy live in your job and your monitors — the cron expression itself does
not weigh dumps or page anyone.

## Key takeaways

- Starting the process is not success; clearing zero bytes is not success either.
- Refresh last-success only when the dump looks like last-good — or when you deliberately
  re-baseline after a real, documented change.
- Combine flock (mutual exclusion) + size-band comparison + age-based alerting.

## References

- Original article: [Non-empty is not a healthy backup](https://dev.to/ameenusman/non-empty-is-not-a-healthy-backup-32fh)
- Related in KB: [Postgres 3-2-1 Backups With restic](howto-postgres-321-backups-restore-drill.md) — restore drills are the other half of backup verification

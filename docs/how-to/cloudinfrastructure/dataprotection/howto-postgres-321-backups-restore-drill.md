---
title: 'Postgres 3-2-1 Backups With restic: Append-Only Off-Site Copies and a Monthly
  Restore Drill'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: data-protection
source: DEV.to Tech News
source_url: https://dev.to/sanjay_singh_1/backups-arent-real-until-youve-restored-them-postgres-3-2-1-and-a-monthly-restore-drill-for-5415
date: 2026-12-10
keywords:
- knowledge-base
- data-protection
- cloud-infrastructure
- how-to
---
# Postgres 3-2-1 Backups With restic: Append-Only Off-Site Copies and a Monthly Restore Drill

![Three-machine backup topology with asymmetric credentials](howto-postgres-321-backups-restore-drill.svg)

**A backup you have never restored is a hope, not a backup.** This procedure makes
backups survive a compromised server, proves they restore, and alerts when either
stops being true.

## 1. Fix RPO/RTO before choosing tools

- **RPO** (recovery point objective): how much *data* you can lose, in time.
- **RTO** (recovery time objective): how long you can afford to be *down*.
- Nightly `pg_dump` ⇒ RPO ≈ 24 h. When that stops being acceptable, move to PITR
  (base backup + continuous WAL archiving): `wal_level = replica` (or higher),
  `archive_mode = on`, and an `archive_command` that returns zero **only on success**
  and never overwrites an existing file. `pg_dump` output is logical and **cannot**
  be part of continuous archiving. A failing `archive_command` is dangerous: WAL
  piles up in `pg_wal/` until the disk fills and the database goes down — monitor it.
  Put `postgresql.conf`/`pg_hba.conf` in git (backups don't include them). At that
  point prefer pgBackRest or WAL-G, or a managed database with PITR.

## 2. Apply 3-2-1 with three machines and asymmetric credentials

| Machine | Runs | Credentials |
| --- | --- | --- |
| Database host | `backup-pg.sh`, nightly | **Can add backups, cannot delete them** |
| Maintenance host | `restic-maintenance.sh`, weekly | Full access, kept off the production network |
| Drill host | `restore-drill.sh`, monthly | Read-only, where the backend allows it |

- Copy 1: live database. Copy 2: dump on the DB host (convenience — dies with the host).
  Copy 3: encrypted **before leaving the machine**, at a *different provider and account*.
- **`forget`/`prune` need full read+write+delete** ⇒ they may run only from the
  maintenance host, never from the backed-up server.
- With restic's `rest-server`, the client uses **`--append-only`**: creating backups
  is allowed, deletion/modification refused; a `forget` attempt from the client fails.
- With an S3-compatible bucket instead: enable **bucket versioning** and give the
  backup key put/get but **no delete-object-version, no versioning/lifecycle
  changes**. Don't deny *all* deletes — restic must create/remove its own lock files.
  Avoid Object Lock in compliance mode: it blocks your own `prune`.
- Retention must use **`--keep-within`** (time-based), not "keep last N": on a repo
  an attacker can add to, a flood of fake snapshots pushes real snapshots outside a
  count-based window.
- **Test it from the database host**: attempt to delete a snapshot with the backup
  credentials. It must fail, or the data must be recoverable.
- Restic's repository password *is* the backup: keep it in a password manager plus a
  sealed offline copy; the drill host gets it from the password manager, never from
  the DB host.

## 3. Verify before a backup counts

- Nightly `pg_dump`, verified with **`pg_restore --list`** plus a **minimum-size
  guard** (an empty dump passes a plain exit-code check).
- Use a read-only backup login (`pg_read_all_data`); check RLS if you rely on it.
- **Write the Prometheus success metric only after the off-site upload succeeds** —
  otherwise "green" only means the local dump ran.

## 4. Monthly restore drill (the actual proof)

Restore the off-site copy into a **scratch database on a non-production machine**:
restore, run checks against real data (row counts, spot queries), and **measure the
elapsed time** against your RTO. Roughly an hour per month turns a disaster from an
unknown into a rehearsed procedure.

## 5. Alert on staleness, not just failure

Prometheus/alert rules that catch the silent failures:

- `BackupTooOld` — last good backup older than RPO window
- `BackupMetricMissing` — job died before writing its metric
- `BackupSuspiciouslySmall` — size guard tripped
- `RestoreDrillOverdue` — more than a month since last drill
- `RestoreSlowerThanRTO` — last drill exceeded RTO

## 6. Cover the rest of the estate

Uploaded files: bucket versioning + second-provider copy. Redis: not backed up
(sessions/caches are rebuildable). Code/infra config: git **with a clone that isn't
only on GitHub**. Grafana dashboards: exported JSON in git. Secrets: password
manager + sealed offline backup password. Keep a written disaster runbook and
rehearse a rebuild-from-git yearly.

## References

- DEV.to post: [Backups Aren't Real Until You've Restored Them](https://dev.to/sanjay_singh_1/backups-arent-real-until-youve-restored-them-postgres-3-2-1-and-a-monthly-restore-drill-for-5415)
- restic backup-protection guidance: [restic docs — how the backup process works / append-only mode](https://restic.readthedocs.io/en/stable/077_check_backup.html)
- PostgreSQL continuous archiving / PITR: [PostgreSQL docs — Continuous Archiving and Point-in-Time Recovery](https://www.postgresql.org/docs/current/continuous-archiving.html)
- Related: [[howto-google-drive-backup-rclone-docker-no-sudo]], [[explanation-envelope-encryption-and-key-types]]

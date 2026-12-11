---
title: Preventing SQLite and Upload Loss Across Redeploys on Railway, Render and Heroku
diataxis: How-to Guide
domain: cloud-infrastructure
topic: paas-operations
source: DEV.to
source_url: https://dev.to/hpoyrazk/sqlite-data-or-uploads-lost-after-a-redeploy-on-railway-render-or-heroku-3mne
date: '2026-12-11'
keywords:
- knowledge-base
- paas-operations
- cloud-infrastructure
- how-to
---
# Preventing SQLite and Upload Loss Across Redeploys on Railway, Render and Heroku

## Problem
On container-based PaaSes, **every deploy starts from a fresh copy of the container filesystem**. Any SQLite file or uploaded file the app wrote locally is destroyed when the old container is removed. The data usually sits where nobody thinks of it as storage: Django's default `db.sqlite3`, n8n's `/home/node/.n8n/database.sqlite`, `public/uploads`, `media/`, or `./data`.

Find the at-risk paths before your next deploy:

```bash
grep -rniE "sqlite|upload|\./data" --exclude-dir=node_modules --exclude-dir=.git .
```

## Platform behavior (checked Dec 2026)

| Platform | On redeploy | What survives | Recovery |
|---|---|---|---|
| Railway | All storage outside a Railway **volume** is ephemeral and wiped; even platform-initiated deploys (Railway Metal move) wipe it | Files under the volume's mount path | **None** — a Railway employee confirmed no snapshot/recovery window once a container is removed |
| Render | Without a **persistent disk**, all local file changes are lost on every redeploy/restart | Files under the disk's mount path (paid services; disk has daily snapshots kept 7 days) | None documented for the ephemeral filesystem |
| Heroku | Dyno files deleted on every deploy, config-var/add-on change, and **at least daily**; each dyno has its own copy | Nothing written on the dyno | None — Heroku's own docs say a SQLite app loses its DB at least once a day |

## Fix option 1: keep data on the platform (volume/disk)
**Railway** — attach a volume mounted at the exact write path. Apps live in `/app`, so an app writing `./data` needs the volume at `/app/data`. Constraints: one volume per service, no replicas with a volume, short downtime per redeploy (a volume cannot mount into two deployments at once), and volumes are **not mounted during build or pre-deploy commands**.

**Render** — upgrade to a paid instance type and add a persistent disk at the data path: native runtime → under `/opt/render/project/src` (e.g. `/opt/render/project/src/storage`); Docker → under the Dockerfile `WORKDIR`. Constraints: single instance, **zero-downtime deploys are lost** (old instance stops before new starts), and build/pre-deploy/one-off jobs cannot reach the disk.

**Heroku** — there is *no disk to attach*; the only option is fix option 2 (Postgres + S3, per Heroku's own guidance).

Trade-off: a volume pins you to one instance; managed database + object storage keep data **and** allow horizontal scaling on all three platforms.

## Fix option 2: move data off the instance
- **Records** → managed PostgreSQL instead of a SQLite file (a Django migration can preserve existing IDs).
- **Files** → S3-compatible bucket instead of a local uploads folder (copy existing files preserving URLs).
- If the file was already lost in a redeploy: nothing remains on the old container — restore from your last backup/export.

## Checklist
1. `grep` the codebase for sqlite/upload/data paths (command above).
2. For each path: volume/disk mounted at the **exact** write path, or migrated to Postgres/S3.
3. Verify writes survive: deploy, write, redeploy, read back.
4. Remember build-stage caveats: Railway volumes absent during build; Render disks unreachable from build/pre-deploy/one-off jobs.

## References
- Original article: [DEV.to — SQLite data or uploads lost after a redeploy](https://dev.to/hpoyrazk/sqlite-data-or-uploads-lost-after-a-redeploy-on-railway-render-or-heroku-3mne)
- Platform docs: [Railway volumes](https://docs.railway.com/volumes), [Render persistent disks](https://render.com/docs/disks), [SQLite on Heroku](https://devcenter.heroku.com/articles/sqlite3), [Heroku dyno restarts](https://devcenter.heroku.com/articles/dyno-restarts)
- Related in vault: `cloud-infrastructure/object-storage/`, `cloud-infrastructure/docker/`

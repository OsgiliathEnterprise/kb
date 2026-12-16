---
title: 'Self-Host n8n on a VPS: Sizing, Docker Compose and Production Mistakes to
  Avoid'
diataxis: How-to Guide
domain: developer-tools-practices
topic: workflow-automation
source: DEV.to Tech News
source_url: https://dev.to/rkprachit/self-host-n8n-on-a-vps-in-india-2027-sizing-docker-compose-and-the-5-mistakes-to-avoid-1n9m
date: 2026-12-16
keywords:
- knowledge-base
- workflow-automation
- developer-tools-practices
- how-to
---
# Self-Host n8n on a VPS: Sizing, Docker Compose and Production Mistakes to Avoid

n8n runs fine on a small VPS, but tutorial defaults break in production: workflows stop after a restart, webhooks stop arriving, or the database fills up. This note covers sizing, a working Docker Compose setup, and the five most common production mistakes.

## Step 1: Size the VPS

| Workload | RAM | vCPU | Notes |
| --- | --- | --- | --- |
| A few simple workflows, light webhooks | 2 GB | 1–2 | Works, little headroom |
| A business running dozens of workflows | 4–8 GB | 2–4 | Sensible starting point |
| Heavy workflows, big payloads, many runs/min | 16 GB+ | 4+ | Add queue mode |

**RAM is the limit you hit first** — n8n keeps running-execution data in memory, so workflows handling large files or long lists need room.

Choose a region close to the services your workflows call (latency + webhook whitelisting on a fixed public IPv4; also simplifies data-residency answers if you move personal data).

## Step 2: Docker Compose (Postgres-backed)

Install Docker, point a domain at the server IP, save as `docker-compose.yml` (replace passwords and domain):

```yaml
services:
  db:
    image: postgres:16
    restart: unless-stopped
    environment:
      POSTGRES_USER: n8n
      POSTGRES_PASSWORD: CHANGE_ME
      POSTGRES_DB: n8n
    volumes:
      - db_data:/var/lib/postgresql/data

  n8n:
    image: docker.n8n.io/n8nio/n8n
    restart: unless-stopped
    depends_on:
      - db
    ports:
      - "127.0.0.1:5678:5678"
    environment:
      DB_TYPE: postgresdb
      DB_POSTGRESDB_HOST: db
      DB_POSTGRESDB_USER: n8n
      DB_POSTGRESDB_PASSWORD: CHANGE_ME
      DB_POSTGRESDB_DATABASE: n8n
      N8N_HOST: n8n.example.com
      N8N_PROTOCOL: https
      WEBHOOK_URL: https://n8n.example.com/
      N8N_ENCRYPTION_KEY: LONG_RANDOM_STRING
      GENERIC_TIMEZONE: Asia/Kolkata
      TZ: Asia/Kolkata
      EXECUTIONS_DATA_PRUNE: "true"
      EXECUTIONS_DATA_MAX_AGE: "336"
    volumes:
      - n8n_data:/home/node/.n8n

volumes:
  db_data:
  n8n_data:
```

Put a reverse proxy (Caddy or nginx) in front of port 5678 to terminate HTTPS (note the port is bound to `127.0.0.1` only — the proxy must run on the host). Then:

```bash
docker compose up -d
```

## Step 3: Avoid the five classic mistakes

1. **No fixed encryption key.** If `N8N_ENCRYPTION_KEY` changes or is lost, every saved credential becomes unreadable. Set it once, store a copy off-server.
2. **Wrong `WEBHOOK_URL`.** Missing or `localhost` → n8n advertises webhook URLs that external services cannot reach. Set it to your public HTTPS address.
3. **Default SQLite for a busy instance.** Fine for testing; use Postgres in production.
4. **Execution history never pruned.** Every run is stored; the DB grows without limit. `EXECUTIONS_DATA_PRUNE=true` + `EXECUTIONS_DATA_MAX_AGE=336` keeps two weeks (hours).
5. **No backup.** Back up the Postgres database **and the encryption key**. A nightly dump copied to a second location suffices for most teams.

## Step 4: Scale to queue mode only when needed

If workflows queue up or the editor slows during heavy runs, switch to queue mode: one main n8n process + Redis + one or more worker processes executing jobs. This spreads load across CPU cores and lets you add workers as you grow. Start single-instance; move to queue mode only when you actually see queues.

### Queue-mode gotchas (enriched 2026-12-16)

From the official queue-mode docs and practitioner compose files, the failure modes that make a queue-mode stack "start healthy and fail at the first execution":

- **`EXECUTIONS_MODE=queue` must be set on main *and* every worker.** A worker started without it silently runs as a regular instance and never touches the queue.
- **The encryption key must be byte-identical on every container.** A worker with a different `N8N_ENCRYPTION_KEY` reads the credential row, fails to decrypt, and the execution dies with an unhelpful credential error. Generate once (`openssl rand -hex 32`), keep in `.env`, reference from main, workers, and webhook processors.
- **`filesystem` binary-data mode is not supported in queue mode** — workers can't see main's local disk. Use `N8N_DEFAULT_BINARY_DATA_MODE=database` (or S3/Azure) on every process; the removed pre-2.0 in-memory `default` mode is not an option.
- **Since n8n 2.0 every Code node runs in an external task runner**: each n8n process needs its own `n8nio/runners` sidecar pointed at its own broker (port 5679), all sharing `N8N_RUNNERS_AUTH_TOKEN` and the same version tag. A worker cannot borrow main's runner.
- **Only these Redis vars do anything**: `QUEUE_BULL_REDIS_HOST/PORT/PASSWORD/DB` (plus `QUEUE_BULL_REDIS_TLS`, `QUEUE_BULL_REDIS_TIMEOUT_THRESHOLD` default 10000 ms, `N8N_GRACEFUL_SHUTDOWN_TIMEOUT` default 30 s). Redis-shaped variables copied from old guides are dead config.
- **`OFFLOAD_MANUAL_EXECUTIONS_TO_WORKERS=true`** — without it, "Test workflow" clicks still execute on main, exactly the load you moved off main.
- **Worker health**: set `QUEUE_HEALTH_CHECK_ACTIVE=true` to expose `/healthz` and `/healthz/readiness` (readiness checks live DB+Redis connections); the n8n image ships no `curl`, so write healthchecks with `node -e "require('http')…"` or a curl-free method — a curl-based healthcheck restart-loops and looks like an n8n bug.
- **Concurrency**: n8n recommends worker concurrency ≥ 5; low concurrency × many workers can exhaust the Postgres connection pool.
- **Redis memory for webhook responses**: worker→main response relay is capped by `N8N_WEBHOOK_RESPONSE_RELAY_SIZE_MAX` (default 64 MiB, budget ~1.5× in Redis per in-flight response); above that, enable `N8N_WEBHOOK_RESPONSE_RELAY_OFFLOAD_ENABLED=true` with a shared binary-data store.
- **Prove the queue works**: run a Code node with a `Wait 30s` and watch `docker compose logs -f n8n n8n-worker` — main must log *enqueuing*, the worker *executing*; then `redis-cli --scan --pattern 'bull:*'` to confirm the queue drains.

## Step 5: Go-live checks

Before relying on the instance, test:
- a restart (`docker compose restart` — workflows must survive),
- a webhook from outside the network,
- a restore from backup.

## Backups that actually restore (enriched 2026-12-16)

Per the official backup/restore docs, a *complete* backup of a self-hosted instance has two mandatory parts — teams routinely back up only one and lose everything:

1. **The Postgres database** (`pg_dump -U n8n -Fc n8n` — the `-Fc` custom format is what `pg_restore` reads). Take it while n8n runs; verify with `pg_restore -l`.
2. **The `.n8n` user folder** (Docker: the `n8n_data` volume at `/home/node/.n8n`). It holds the `config` file with the **credential encryption key** — without the matching key, a restored database is undecryptable. Also back up `.env` and `docker-compose.yml`, plus any S3/Azure binary-data storage and `N8N_CUSTOM_EXTENSIONS` node directories.

Hard rules:

- **Never `docker compose down -v`** on an existing instance — it deletes the volume holding the encryption key along with the DB. You restore the database fine and every saved credential is unreadable. Delete only the `db` volume when deliberately replacing it.
- **Never change `N8N_ENCRYPTION_KEY` on an existing database.** n8n won't start with a mismatching key ("Mismatching encryption keys…") and can't re-encrypt old rows; if the key is compromised, migrate to a new database/instance (there is a separate encryption-key-rotation procedure for planned rotation).
- **`n8n export:workflow --backup` / `export:credentials --backup` are *not* a full backup** — they contain workflows and credentials only, no users/roles, no execution history, no variables, and no instance settings (notably not the encryption key). Enough to move workflows between instances; insufficient to recover one. On a fresh instance, complete owner setup *before* importing, and note imported workflows come back deactivated (`--activeState=fromJson` works only in queue/multi-main mode).
- `--decrypted` credential exports are plaintext secrets — store like the credentials themselves and delete after restore. A practical post-restore proof: `n8n export:credentials --all --decrypted --output=/tmp/check.json && rm /tmp/check.json` succeeds only if the key matches.
- Start **Postgres alone** before importing a dump (`docker compose up -d postgres` → restore → `docker compose up -d`), otherwise n8n creates its schema first and the import collides.
- Postgres 18 note: it moved its default data dir — pin `PGDATA=/var/lib/postgresql/data` in compose or a major-version bump starts an "empty" database; a 16→18 upgrade is `pg_dumpall` out / `psql` in (n8n offline during the swap).

## Licensing note

n8n uses the **Sustainable Use License**: internal business automation is allowed; offering n8n itself as a hosted product to others needs a commercial agreement. Read the current license text before building a business on it.

## References

- [Self-Host n8n on a VPS (2027): Sizing, Docker Compose and the 5 Mistakes to Avoid — DEV.to](https://dev.to/rkprachit/self-host-n8n-on-a-vps-in-india-2027-sizing-docker-compose-and-the-5-mistakes-to-avoid-1n9m) (original article)
- [n8n docs: hosting configuration](https://docs.n8n.io/hosting/)
- [n8n docs: enable queue mode](https://docs.n8n.io/deploy/host-n8n/configure-n8n/scaling/enable-queue-mode)
- [n8n docs: queue-mode environment variables](https://docs.n8n.io/deploy/host-n8n/configure-n8n/basic-configuration/use-environment-variables/queue-mode)
- [n8n docs: back up and restore](https://docs.n8n.io/deploy/host-n8n/keep-n8n-running/backup-and-restore)
- [n8n docs: set a custom encryption key](https://docs.n8n.io/deploy/host-n8n/configure-n8n/basic-configuration/configuration-examples/set-a-custom-encryption-key)
- [n8n-hosting reference compose (Postgres + worker + runners)](https://github.com/n8n-io/n8n-hosting/blob/main/docker-compose/withPostgresAndWorker/docker-compose.yml)
- [n8n Sustainable Use License](https://docs.n8n.io/sustainable-use-license/)

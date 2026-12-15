---
title: 'Self-Host n8n on a VPS: Sizing, Docker Compose and Production Mistakes to
  Avoid'
diataxis: How-to Guide
domain: developer-tools-practices
topic: workflow-automation
source: DEV.to Tech News
source_url: https://dev.to/rkprachit/self-host-n8n-on-a-vps-in-india-2027-sizing-docker-compose-and-the-5-mistakes-to-avoid-1n9m
date: 2026-12-15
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

## Step 5: Go-live checks

Before relying on the instance, test:
- a restart (`docker compose restart` — workflows must survive),
- a webhook from outside the network,
- a restore from backup.

## Licensing note

n8n uses the **Sustainable Use License**: internal business automation is allowed; offering n8n itself as a hosted product to others needs a commercial agreement. Read the current license text before building a business on it.

## References

- [Self-Host n8n on a VPS (2027): Sizing, Docker Compose and the 5 Mistakes to Avoid — DEV.to](https://dev.to/rkprachit/self-host-n8n-on-a-vps-in-india-2027-sizing-docker-compose-and-the-5-mistakes-to-avoid-1n9m) (original article)
- [n8n docs: hosting configuration](https://docs.n8n.io/hosting/)
- [n8n Sustainable Use License](https://docs.n8n.io/sustainable-use-license/)

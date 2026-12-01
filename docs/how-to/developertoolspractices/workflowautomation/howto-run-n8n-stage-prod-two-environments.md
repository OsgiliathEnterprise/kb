---
title: How to Run n8n in Production with Separate Stage and Prod Environments
diataxis: How-to Guide
domain: developer-tools-practices
topic: workflow-automation
source: DEV.to Tech News
source_url: https://dev.to/kubmeta/n8n-in-production-stage-prod-and-why-nobody-edits-workflows-on-prod-3if3
date: 2026-12-01
keywords:
- knowledge-base
- workflow-automation
- developer-tools-practices
- how-to
---
# How to Run n8n in Production with Separate Stage and Prod Environments

## The Problem This Solves

A typical first self-hosted n8n is a footgun: one instance, editor open to the internet, SQLite on a Docker volume, image tag `latest`, workflows changed directly where they run. That works until someone saves a half-finished change to a live workflow, or an image update changes a setting overnight.

The target state: **two separate instances (stage and production), each with its own database; the editor behind Cloudflare Access; nothing on a public port; every version pinned; a change reaches production only after it has run on stage.**

## Step 1 — Two Environments, Two Compose Files

Stage and production are two Docker Compose projects with the same services: PostgreSQL, n8n, a container for Code node runners, and `cloudflared`. Each has its own project name, volumes, database, and Cloudflare tunnel — they share nothing at runtime, so breaking stage cannot touch production.

Both run from one Git repository: production from a working copy on `main`, stage from a second working copy on the `stage` branch (`git worktree` makes this cheap). Each has its own file — `compose.prod.yml` / `compose.stage.yml` — and every command names it with `-f`. **There is deliberately no `docker-compose.yml`**: without `-f`, `docker compose up` finds no file and does nothing, so nobody can recreate production by typing a command in the wrong directory.

Production compose (shortened):

```yaml
name: n8n-prod                               # stage uses its own name: n8n-stage

services:
  postgres:
    image: postgres:18.6-alpine
    restart: unless-stopped
    environment:
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
      N8N_DB_PASSWORD: ${N8N_DB_PASSWORD}    # init script creates the n8n role and database
    volumes:
      - pg_data:/var/lib/postgresql          # Postgres 18: the volume goes here, not to .../data
      - ./postgres/init.sh:/docker-entrypoint-initdb.d/init.sh:ro
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 5s
      retries: 10

  n8n:
    image: docker.n8n.io/n8nio/n8n:2.48.7
    restart: unless-stopped
    depends_on:
      postgres:
        condition: service_healthy
    environment:
      DB_TYPE: postgresdb
      DB_POSTGRESDB_HOST: postgres
      DB_POSTGRESDB_DATABASE: n8n
      DB_POSTGRESDB_USER: n8n
      DB_POSTGRESDB_PASSWORD: ${N8N_DB_PASSWORD}
      N8N_ENCRYPTION_KEY: ${N8N_ENCRYPTION_KEY}
      N8N_HOST: n8n.example.com
      N8N_PROTOCOL: https
      N8N_WEBHOOK_URL: https://n8n.example.com/
      N8N_PROXY_HOPS: "1"                    # exactly one proxy in front: cloudflared
      N8N_RUNNERS_MODE: external             # Code nodes run in the n8n-runners container
      N8N_RUNNERS_AUTH_TOKEN: ${N8N_RUNNERS_AUTH_TOKEN}
      N8N_RUNNERS_BROKER_LISTEN_ADDRESS: 0.0.0.0
    ports:
      - "127.0.0.1:5778:5678"                # local only; everyone else comes through the tunnel
    volumes:
      - n8n_data:/home/node/.n8n

  n8n-runners:
    image: n8nio/runners:2.48.7              # always the same version as n8n
    restart: unless-stopped
    environment:
      N8N_RUNNERS_TASK_BROKER_URI: http://n8n:5679
      N8N_RUNNERS_AUTH_TOKEN: ${N8N_RUNNERS_AUTH_TOKEN}

  cloudflared:
    image: cloudflare/cloudflared:2026.10.3
    restart: unless-stopped
    command: tunnel --no-autoupdate run
    environment:
      TUNNEL_TOKEN: ${CLOUDFLARE_TUNNEL_TOKEN}

volumes:
  pg_data:
  n8n_data:
```

Three settings matter more than they look:

- **`N8N_WEBHOOK_URL`.** Without it, n8n builds webhook URLs from its own host and port, and external services get an address with `:5678` they cannot reach. Older guides use `WEBHOOK_URL`, which is deprecated in n8n 2.x.
- **`N8N_PROXY_HOPS: "1"`.** Exactly one proxy in front of n8n, so it can trust the forwarded headers for client address and protocol.
- **`N8N_RUNNERS_MODE: external`.** Code nodes (JavaScript and Python) run in a separate `n8nio/runners` container with no access to the n8n database or volumes.

## Step 2 — PostgreSQL Instead of SQLite

SQLite is fine for trying n8n; for anything a business depends on, use PostgreSQL. `pg_dump` takes a consistent backup while n8n keeps running (with SQLite you copy a file that may be mid-write). Give n8n its own role that owns only its own database. PostgreSQL is also the base for queue mode with Redis and separate workers when one n8n process stops being enough.

Two pitfalls: Postgres 18 images expect the volume at `/var/lib/postgresql`, **not** `/var/lib/postgresql/data` like older guides say; and n8n waits on the `pg_isready` healthcheck, so after a reboot it does not start before the database accepts connections.

## Step 3 — No Public Ports: Cloudflare Tunnel

`cloudflared` opens an *outbound* connection to Cloudflare and receives the hostname's traffic through it — no inbound ports, no public IP, no certificate management (TLS ends at Cloudflare). n8n itself binds to `127.0.0.1`.

Keep tunnels, routes, and DNS records in Terraform with three properties: a catch-all `http_status: 404` route so an unconfigured hostname never reaches a service; `prevent_destroy` on the tunnel (a recreated tunnel gets a new token and every `cloudflared` using the old one stops connecting); and the DNS record depends on its Access application, so the address goes live only after login is in front of it.

## Step 4 — Cloudflare Access in Front of the Editor

The whole hostname sits behind an Access application: before the n8n login page appears, Cloudflare asks for an email and sends a one-time code; only addresses on a short list get one; sessions last 24 hours. After that comes normal n8n login — an attacker must pass two different systems.

Webhooks are the exception (Telegram or a payment provider cannot log in). Each webhook path gets its own narrow hole: a separate Access application on that path with a bypass policy limited to the sender's published IP ranges — in Access, the application with the more specific path wins over the one on the whole hostname. Example for Telegram:

```hcl
# Telegram's webhook source ranges, from core.telegram.org/bots/webhooks
resource "cloudflare_zero_trust_access_policy" "telegram_webhook" {
  account_id = var.account_id
  name       = "n8n: Telegram webhook without login"
  decision   = "bypass"
  include = [
    { ip = { ip = "149.154.160.0/20" } },
    { ip = { ip = "91.108.4.0/22" } },
  ]
}

resource "cloudflare_zero_trust_access_application" "telegram_webhook" {
  account_id   = var.account_id
  name         = "n8n: Telegram webhook"
  type         = "self_hosted"
  domain       = "n8n.example.com/webhook"
  destinations = [{ type = "public", uri = "n8n.example.com/webhook" }]
  policies = [
    { id = cloudflare_zero_trust_access_policy.telegram_webhook.id, precedence = 1 },
    { id = cloudflare_zero_trust_access_policy.team.id, precedence = 2 },
  ]
}
```

Three rules for these holes:

1. **A bypass always has both a path and source IPs** — the Terraform module refuses to plan a bypass with an empty IP list (that would open the path to the whole internet).
2. **The workflow still checks a secret.** Telegram sends the `X-Telegram-Bot-Api-Secret-Token` header set at webhook registration, and n8n checks it. IP ranges are a filter, not authentication.
3. **If a sender does not publish its IP ranges**, the path must stay open to everyone, and the workflow must verify a signature or shared secret on every request.

## Step 5 — Changes Go Through Stage (Nobody Edits Workflows on Prod)

The rule: nobody edits a workflow in production. The editor is not the risk — the risk is what a change made there *skips*: the JSON in Git goes stale and the next stage release silently overwrites the edit; a test execution uses production credentials, sending real messages and writing real rows; and nobody else sees what changed or why.

The promotion flow:

```bash
# stage working copy, branch "stage": export the tested workflow into the repository
docker compose -f compose.stage.yml exec -T n8n \
  n8n export:workflow --id=<id> --output=/tmp/wf.json </dev/null
docker compose -f compose.stage.yml cp n8n:/tmp/wf.json workflows/orders-sync.json
git add workflows/orders-sync.json && git commit -m "orders-sync: retry on 429"
git push origin stage

# production working copy, branch "main": take exactly that commit, then import and publish
cd /srv/n8n
git fetch origin && git merge --ff-only origin/stage   # refuses if main has anything stage lacks
docker compose -f compose.prod.yml cp workflows/orders-sync.json n8n:/tmp/wf.json
docker compose -f compose.prod.yml exec -T n8n n8n import:workflow --input=/tmp/wf.json </dev/null
docker compose -f compose.prod.yml exec -T n8n n8n publish:workflow --id=<id> </dev/null
```

Details that matter: on stage, imported workflows are inactive by default and run by hand; the exported JSON keeps the workflow ID, so import *replaces* the workflow instead of creating a copy; `--ff-only` guarantees production never runs anything stage has not run; `-T` and `</dev/null` make `docker compose exec` behave in scripts like it does in a terminal.

Decide up front:

- **Credentials:** sharing `N8N_ENCRYPTION_KEY` between stage and prod lets credentials move between them — but stage becomes as sensitive as production, so put it behind the same Access policy. Where an API offers read-only keys, give stage those.
- **Shared rate limits:** if both environments call the same API with the same account they share its limits; keep stage workflows off schedules (manual runs only, outside prod collection windows).

The one change fine to make directly on production: switching a broken workflow *off*. The fix then goes through stage like everything else.

## Step 6 — Pinned Versions and an Upgrade Routine

Every image has an exact tag (`n8n:2.48.7`, `runners:2.48.7`, `postgres:18.6-alpine`, `cloudflared:2026.10.3`). Never `latest`; `cloudflared` runs with `--no-autoupdate`. An upgrade is a commit that goes through stage like a workflow change:

1. **Read the release notes** between the two versions for breaking changes and renamed settings (their last 2.46.6 → 2.48.7 upgrade replaced `WEBHOOK_URL` with `N8N_WEBHOOK_URL`).
2. **Bump n8n and runners together on stage** — they must run the same version.
3. **Compare runner config with the new image:**

   ```bash
   diff <(docker run --rm --entrypoint cat n8nio/runners:2.48.7 /etc/n8n-task-runners.json) \
        n8n/task-runners.json
   ```

   By default the runner allows only `crypto` and `moment` in JavaScript and no modules in Python; a mounted `task-runners.json` that widens the allowlist must match the image in everything else.
4. **Run the smoke test** — a small workflow with one JavaScript and one Python Code node that fails unless both produce output (`tools/smoke-test.sh stage`).
5. **Run the real workflows on stage**, including webhooks.
6. **Release to production:** fresh backup, fast-forward `main`, `docker compose -f compose.prod.yml up -d`.

Only one environment changes at a time — if the new version breaks something, production is still on the old one.

## Step 7 — Backups

Nightly backups, an offsite copy, and a restore test. (`pg_dump` against PostgreSQL makes this a single consistent command while n8n keeps running.)

## References

- [DEV.to: n8n in production: stage, prod, and why nobody edits workflows on prod](https://dev.to/kubmeta/n8n-in-production-stage-prod-and-why-nobody-edits-workflows-on-prod-3if3)
- [n8n documentation](https://docs.n8n.io/)

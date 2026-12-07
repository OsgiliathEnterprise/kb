---
title: How to Read a Hour of Edge Logs for Secret-Hunting Bots (and Fix the Soft-200
  SPA Trap)
diataxis: How-to Guide
domain: security-privacy
topic: web-security
source: DEV.to Tech News
source_url: https://dev.to/girish_r/one-hour-of-cloudflare-logs-60-of-requests-were-bots-hunting-for-secrets-39oa
date: '2026-12-07'
keywords:
- knowledge-base
- web-security
- security-privacy
- how-to
---
# How to Read an Hour of Edge Logs for Secret-Hunting Bots

On 2026-12-04, `specpilot.dev` served 435 requests in one hour (06:22–07:21 UTC). **260 of them (~60%) came from 7 bot IPs hunting for files that should never be on a web server.** Reading the raw Cloudflare log line by line — not buying a scanner — is the cheapest attack-surface review available, and it exposed one real misconfiguration on the origin.

## Step 1: Export and bucket the paths

Pull the raw edge log for one hour and group by requested path family. The observed split is a reliable template of what scanners want:

| Requests | Target family |
| --- | --- |
| 171 | `.env` variants — `/.env`, `/.env.production`, `/.env.bak`, `/.env.swp`, plus ~130 folder prefixes (`/api/`, `/laravel/`, `/docker/`, `/jenkins/`, `/postmark/`, `/var/www/html/`) → 164 distinct paths |
| 44 | PHP/debug pages — `phpinfo.php` in every folder, plus `.bak`, `.old`, `~` copies |
| 19 | VCS metadata — `/.git/config`, `/.svn/entries`, `/.svn/wc.db`, `/.hg/requires` |
| 13 | cloud credential JSON — `credentials.json`, `gcp-key.json`, `firebase-adminsdk.json`, `application_default_credentials.json` |
| 8 | homepage + JS bundle (stack fingerprinting, not hunting) |
| 4 | WordPress — `POST /xmlrpc.php`, `/wp-admin/admin-ajax.php` |
| 1 | database backup — `backup.sql.gz` |

The folder names in the word list are a map of every stack the script author has seen leak before (Laravel, Symfony, Next, Nuxt, Kubernetes, Terraform, CI runners, mail providers). The site runs none of them; trying a path costs the scanner nothing.

## Step 2: Read the sequence, not just the hits

Two behavioural playbooks show up and they need different responses.

**The fire hose.** One Google Cloud IP (Brazil range) sent **226 requests in 42 seconds** (>5/s) to a forgotten `v1.` subdomain: homepage first, then a few `POST /`, then `/.git/config`, then the whole `.env` word list, then debug pages, then cloud credentials. Three `POST`s were blocked at the edge (403); one reached origin and got 405.

**The stack-aware scanner.** A Cloudflare-owned Singapore range made only 14 requests over 42 seconds: homepage → **compiled JavaScript bundle** → 16-second pause → targeted list. It asked for `/.dev.vars`, the file Cloudflare Wrangler uses for local Worker secrets — a path only worth requesting if you already concluded the site runs on Workers/Pages. It also tried `wp-config.php` (WAF answered 403). Fingerprinting from bundle or response headers upgrades a generic spray into a stack-specific one.

**Reliable tells across all traffic:**
- **Not one scanner fetched `robots.txt`.** Only search engines and link-preview bots did. A `Disallow` line is a request to polite crawlers, not a control.
- Version-control leftovers and WordPress probes complete in under a second per visitor — a handful of requests, no learning.
- Baseline your benign traffic in the same window (here: 133 MCP-endpoint calls from 20 IPs, one of them a monitor polling every two minutes) so a periodic poller does not read as beaconing.

## Step 3: Fix the soft-200 SPA trap

On the main site every probe got an honest `404` and two scanners left after 6 and 12 paths. On the retired `v1.specpilot.dev`, **222 of 226 probes got `200 OK` — including `/.env`, `/.git/config` and `credentials.json`** — because the single-page app has a catch-all route serving `index.html` for any unknown path. Nothing leaked (`v1.specpilot.dev/.env` returns the old HTML page), yet a soft 200 damages you three ways:

1. **It lies to the scanner.** 222 "hits" on one host is exactly the signal that gets a domain queued for a closer look.
2. **It lies to you.** In the logs, a genuinely exposed `.env` and a harmless SPA fallback are indistinguishable without re-fetching the URL.
3. **It costs compute.** None of the 222 responses were cached; every one round-tripped to origin.

Fixes, each a one-line rule that must be written down where tooling checks it:

- Unknown paths return a real `404` (disable the catch-all for paths that do not look like client-side routes, or exclude dotfile/secret paths before the SPA fallback).
- Retired hosts redirect or return `410`, never serve the old app.
- Rate-limit per IP on unknown paths — five requests per second is not a person; a modest limit kills the fire hose in its first seconds.
- No secrets in build output; check that `.env*`, `*.pem`, `credentials*.json` are never committed to the served bundle directory.
- Read the logs once a month: ten minutes with a CSV export beats any scanner purchase.

## Probe disposition (diagram)

![Secret-hunting bot traffic: path families, two scanner playbooks, and the soft-200 catch-all trap](secret-hunting-bot-traffic.svg)

## References

- **DEV.to post (one hour of Cloudflare logs):** [https://dev.to/girish_r/one-hour-of-cloudflare-logs-60-of-requests-were-bots-hunting-for-secrets-39oa](https://dev.to/girish_r/one-hour-of-cloudflare-logs-60-of-requests-were-bots-hunting-for-secrets-39oa)
- **Full log breakdown and checklist (SpecPilot blog):** [https://specpilot.dev/blog/bots-hunting-for-secrets-one-hour-of-logs](https://specpilot.dev/blog/bots-hunting-for-secrets-one-hour-of-logs)
- Related in KB: [[howto-adaptive-waf-hardening-co-evolving-llm-agents]], [[howto-build-recon-notes-checklist-for-target-prioritization]]

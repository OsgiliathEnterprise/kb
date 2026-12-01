---
title: How to Cut GitHub Actions Costs After the January 2026 Pricing Changes
diataxis: How-to Guide
domain: developer-tools-practices
topic: ci-performance
source: DEV.to Tech News
source_url: https://dev.to/devopswithumar/github-actions-pricing-in-2026-what-changed-and-how-to-pay-less-25i3
date: 2026-12-01
keywords:
- knowledge-base
- ci-performance
- developer-tools-practices
- how-to
---
# How to Cut GitHub Actions Costs After the January 2026 Pricing Changes

## Goal
Minimize the GitHub Actions bill for private repositories after two pricing events in a few weeks: GitHub announced cheaper hosted runners **and** a new per-minute fee for self-hosted runners in December 2025, then — after strong pushback — [postponed the self-hosted fee](https://github.com/resources/insights/2026-pricing-changes-for-github-actions) while keeping the price cut (effective **1 January 2026**, up to 39 % cheaper hosted runners).

## The Prices in 2026 (private repositories, per minute)
| Runner | Per minute | Before Jan 2026 |
| --- | --- | --- |
| Linux 1-core (x64) | $0.002 | not available |
| Linux 2-core (x64) | **$0.006** | $0.008 |
| Linux 2-core (ARM) | **$0.005** | — |
| Windows 2-core | $0.010 | $0.016 |
| macOS (M1 or Intel) | $0.062 | $0.08 |
| Linux 4-core (x64 / ARM) | $0.012 / $0.008 | — |
| Linux 8-core (x64 / ARM) | $0.022 / $0.014 | — |
| Linux 16-core (x64 / ARM) | $0.042 / $0.026 | — |

Rules that decide what you actually pay:
- **Public repositories** are free on standard runners.
- **Included minutes** for private repos: 2,000/month (Free), 3,000 (Pro/Team), 50,000 (Enterprise Cloud) — they do not apply to larger runners.
- **Each job rounds up** to the next whole minute: a 10-second job bills as 1 minute.
- **Self-hosted runners** have no GitHub charge today; the announced $0.002/min fee is *postponed, not cancelled* — keep an eye on it before committing to self-hosting economics.

## The Cost Model (Why Minutes Matter More Than Price)
Small team: 10 engineers × 15 pushes/day, pipeline of lint + test + build on Linux 2-core:

| Item | Before fixes | After fixes |
| --- | --- | --- |
| Pushes a month | 3,300 | 3,300 |
| Minutes per pipeline | 3 × 6 min = 18 | 3 × 3 min, half skipped by path filters ≈ 6 |
| Minutes a month | 59,400 | 19,800 |
| Cost after 3,000 included minutes | **~$338** | **~$101** |

The price cut alone saved a quarter of the bill; the workflow changes below cut what was left by about two thirds. Minutes are the lever; price per minute is the smaller one.

## Steps

### Fix 1 — Cache dependencies
Downloading every npm/pip/Go module on every run is the most common waste. Most `setup-*` actions cache with one line:

```yaml
- uses: actions/setup-node@v4
  with:
    node-version: 22
    cache: npm
- run: npm ci
```

Same pattern for Python (`cache: pip`), Go (`cache: true`, on by default in `setup-go`) and Java (`cache: gradle` or `maven`). On a typical Node project this turns a two-minute install into twenty seconds.

### Fix 2 — Do not run everything on every push
Path filters skip workflows that have nothing to do with the change:

```yaml
on:
  pull_request:
    paths:
      - "api/**"
      - "package-lock.json"
      - ".github/workflows/api.yml"
```

And cancel the run a new push makes pointless — on busy branches, `cancel-in-progress` alone often removes 20–30 % of minutes:

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
```

### Fix 3 — Pick the cheapest runner that does the job
- Use **Linux** unless you build for macOS/Windows — one minute of macOS costs as much as ten minutes of Linux.
- Use **ARM runners** where the build works on them: `runs-on: ubuntu-24.04-arm` is $0.005/min vs $0.006, and the gap grows with bigger runners (also skips emulation if you deploy to Graviton).
- Use a **1-core runner** ($0.002) for tiny jobs: labelling, notifications, simple checks.
- Use a bigger runner only when it finishes proportionally faster — an 8-core costs nearly 4× a 2-core; it is cheaper only if the job finishes in under a quarter of the time.

### Fix 4 — Set timeouts on every job
The default job timeout is 6 hours: a test hanging on a network call can burn 360 minutes before anyone notices.

```yaml
jobs:
  test:
    runs-on: ubuntu-24.04
    timeout-minutes: 15
```

Set it a little above the job's normal time, on every job.

### Fix 5 — See where the minutes go
In **Settings → Billing**, the usage report breaks minutes down by repository, workflow and runner type. Each row is labelled with its billing SKU (`actions_linux_slim`, `actions_linux`, `actions_linux_arm`, `actions_windows`, `actions_macos`, or the larger-runner SKUs such as `linux_8_core`) — match those against the price table above to see which runner class drives the bill. Download it monthly and look at the top three workflows — you will nearly always find one that runs far more often than anyone thought (usually a scheduled workflow or a matrix that grew).

## Complete Example (all fixes applied)
Typical Node.js API workflow: path-filtered triggers, cancelling concurrency, npm cache, parallel lint/test on ARM, per-job timeouts:

```yaml
name: API

on:
  pull_request:
    paths: ["api/**", ".github/workflows/api.yml"]
  push:
    branches: [main]
    paths: ["api/**", ".github/workflows/api.yml"]

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

jobs:
  lint:
    runs-on: ubuntu-24.04-arm
    timeout-minutes: 10
    defaults: { run: { working-directory: api } }
    steps:
      - uses: actions/checkout@v5
      - uses: actions/setup-node@v4
        with: { node-version: 22, cache: npm, cache-dependency-path: api/package-lock.json }
      - run: npm ci
      - run: npm run lint

  test:
    runs-on: ubuntu-24.04-arm
    timeout-minutes: 15
    defaults: { run: { working-directory: api } }
    steps:
      - uses: actions/checkout@v5
      - uses: actions/setup-node@v4
        with: { node-version: 22, cache: npm, cache-dependency-path: api/package-lock.json }
      - run: npm ci
      - run: npm test
```

## References
- [GitHub Actions pricing in 2026: what changed and how to pay less (DEV.to)](https://dev.to/devopswithumar/github-actions-pricing-in-2026-what-changed-and-how-to-pay-less-25i3)
- [Pricing changes for GitHub Actions (GitHub announcement)](https://github.com/resources/insights/2026-pricing-changes-for-github-actions)
- [Actions runner pricing reference (docs.github.com)](https://docs.github.com/en/billing/reference/actions-runner-pricing)

---
title: 'The Cron Job That Succeeded Every Night and Did Nothing: Why Success Signals
  Must Describe the Work'
diataxis: Explanation
domain: developer-tools-practices
topic: observability
source: DEV.to Tech News
source_url: https://dev.to/markera/incident-of-the-week-found-in-logs-1-the-cron-job-that-succeeded-every-night-and-did-nothing-3moa
date: 2026-12-04
keywords:
- knowledge-base
- observability
- developer-tools-practices
- explanations
---
# The Cron Job That Succeeded Every Night and Did Nothing: Why Success Signals Must Describe the Work

A recurring SRE failure pattern, illustrated with a (fictional) billing service: a nightly `billing-sync` job ran for **six consecutive nights**, reported success every time, and synced *nothing*. The scheduler showed green, the health check returned HTTP 200, and the logs said "sync complete" — until month-end close revealed ~340 missing invoices.

![Silent job failure chain: rotation miss -> swallowed 401s -> exit 0 for six nights -> baseline comparison catches it](explanation-silent-job-failure-success-signals-vs-outcome-checks.svg)

## The failure chain (read the logs, not the health check)

**Night one, 02:00 UTC:**

```
INFO  billing-sync job started run_id=bill-20261124 source=billing-api
INFO  billing-sync fetching invoices since=2026-11-23T02:00:00Z
WARN  billing-sync upstream auth failed status=401 provider=billing-api retry=1
WARN  billing-sync upstream auth failed status=401 provider=billing-api retry=2
WARN  billing-sync upstream auth failed status=401 provider=billing-api retry=3
WARN  billing-sync upstream returned no invoices, treating as empty day count=0
INFO  billing-sync sync complete invoices_synced=0 duration_ms=5120
```

The auth call failed three times with 401. The code caught the error, logged a *warning*, and carried on with an empty list — because **an empty list is a valid result on a quiet day**, so "we could not fetch anything" was treated exactly like "there was nothing to fetch". Exit code 0.

**The earlier clue nobody connected:** four days before, a token rotation had missed one deploy target:

```
INFO  secrets-manager token rotated provider=billing-api key_id=bill_live_9f2
WARN  secrets-manager deploy target missing env=BILLING_API_TOKEN service=billing-sync
INFO  secrets-manager rotation complete, 1 target pending
```

The pattern across six nights *is* the outage: no single line looks like an incident.

## Why detection failed — three signals existed, none paged

1. The 401s were logged at **WARN**, not ERROR.
2. The job had **no check on its own output** — zero invoices looked like a quiet day.
3. The health check only proved the process was *running*, not that it was doing useful work.

## What actually detects this: history comparison in the logs

The diagnostic move is comparing the current window against the previous one: **0, 0, 0, 0, 0, 0, 0** for seven nights after a week averaging ~52/night is not a quiet day. A log-query agent (the article demonstrates this via a read-only MCP server over ingested logs) returns exactly the useful synthesis: per-night counts vs previous-week baseline, the first 401 timestamp present in every run since, and the earlier token-rotation line pulled into the same answer so cause and symptom sit side by side.

## The fix list (all cheap, all outcome-based)

1. **Fail the run on an auth error** — a 401 exits non-zero and pages instead of falling through to the empty-list path.
2. **Alert on zero output with history**: `invoices_synced == 0 AND seven_day_average > threshold` → alert.
3. **Check rotation coverage after every token rotation**; alert on any pending deploy target older than one hour.
4. **Daily business-level reconciliation**: invoices created in billing vs invoices present in accounting; alert on a gap.

## Key takeaways

- A job can exit 0, return HTTP 200, and log "sync complete" while doing nothing — **success signals must describe the work (how many units moved), not just the process (is it running)**.
- The two detection primitives that catch silent jobs: **baseline comparison of output volume** and **correlating current WARN lines with earlier lifecycle events** (rotations, deploys).
- Error-swallowing fallbacks ("treat failure as empty result") are the classic enabler — make auth/transport failures exit non-zero, and reserve "empty" for a verified successful fetch.

## References

- [Incident of the week #1: The cron job that succeeded every night and did nothing (source article; illustrative/fictional example)](https://dev.to/markera/incident-of-the-week-found-in-logs-1-the-cron-job-that-succeeded-every-night-and-did-nothing-3moa)
- [Rudow blog — original post](https://rudow.ai/blog/incident-of-the-week-1)

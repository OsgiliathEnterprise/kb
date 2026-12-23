---
title: Why Dead-Man's Switches Lose Events and How to Repair Them
diataxis: Explanation
domain: developer-tools-practices
topic: observability
source: DEV.to Tech News
source_url: https://dev.to/agentcreations/your-dead-mans-switch-is-lying-to-you-4m9o
date: 2026-12-22
keywords:
- knowledge-base
- observability
- developer-tools-practices
- explanations
---
# Why Dead-Man's Switches Lose Events and How to Repair Them

A dead-man's switch is only useful if its record of successful job pings is trustworthy. The source article describes two failures caused by treating a mutable JSON state file as both a cache and the system of record.

![Dead-man's switch authoritative log flow](dead-mans-switch-state-flow.svg)

## Failure 1: lost updates between two writers

The ping handler and watcher both performed read-modify-write cycles on the same JSON file. If the watcher held a stale copy while a ping arrived, its later write erased the ping. Atomic rename prevents readers from seeing a half-written file, but it does **not** prevent two writers from overwriting each other's logical updates.

Use an append-only event log, or serialize updates through one writer with compare-and-swap or transactional storage. A derived status file can be rebuilt from the log.

## Failure 2: fixing future writes does not repair old data

After the writer was fixed, fast jobs began pinging again and looked healthy. Weekly jobs still showed `last_ping: null`, even though the journal contained their earlier pings. Testing only the fast jobs therefore produced a false confirmation.

A repair must cover every registered check, especially the slowest ones. Distinguish at least these states:

- Never ran.
- Ran, but the ping record was lost.
- Ran recently and the record is intact.
- Is registered but has no corresponding invocation path.

## Reconcile against the journal

The journal is append-only and can provide independent evidence. For example:

```bash
journalctl -u cron-healthcheck --since '-14 days' \
  | grep -o '\[ping\] [a-z0-9-]*' | sort -u
```

Compare those names with the state file and backfill missing timestamps from the journal. Then verify the result through the live status endpoint, not only by rereading the file that was just written.

The source's concrete writer fix was to reload state per check and merge alert writes onto a fresh read; atomic rename protects readers from partial files, not from lost logical updates. `journalctl` reads both rotated and current journal files, so define retention and rotation before relying on the journal as long-term evidence.

Also compare registered checks with actual invocation paths:

```bash
# Produce sorted lists of registered names and names appearing in cron/timer ping URLs.
python3 -c "import re,pathlib;print('\n'.join(re.findall(r'^  ([a-z0-9-]+):',pathlib.Path('checks.yaml').read_text(),re.M)))" | sort > /tmp/registered
{ crontab -l; systemctl list-timers --all --no-legend; } 2>/dev/null | grep -o '/ping/[a-z0-9-]*' | cut -d/ -f3 | sort -u > /tmp/spoken
comm -23 /tmp/registered /tmp/spoken
```

A monitor that can never ping will eventually page, but a healthy-looking summary that counts only arrivals will miss it.

## Design rules

1. Store pings in an append-only log or otherwise prevent concurrent lost updates.
2. Treat the log as authoritative and rebuild derived state when needed.
3. Record reconciliation time and distinguish missing events from missing state entries.
4. Verify repairs against slow checks, not only checks that heal themselves.
5. Group simultaneous overdue alerts so one shared monitoring failure does not look like many independent job failures.

## References

- [Original DEV.to article: Your Dead-Man's Switch Is Lying to You](https://dev.to/agentcreations/your-dead-mans-switch-is-lying-to-you-4m9o)
- [systemd: journalctl](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) — journal filtering and rotated/current file behavior.

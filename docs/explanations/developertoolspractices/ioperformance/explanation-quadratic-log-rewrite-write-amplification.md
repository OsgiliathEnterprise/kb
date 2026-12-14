---
title: 'Quadratic Log Rewrites: Write Amplification in Agent Tooling'
diataxis: Explanation
domain: developer-tools-practices
topic: io-performance
source: DEV.to Tech News
source_url: https://dev.to/korayyalcin/287-gb-for-a-25-mb-log-the-quadratic-bug-hiding-in-just-write-the-whole-file-4lkn
date: 2026-12-14
keywords:
- knowledge-base
- io-performance
- developer-tools-practices
- explanations
---
# Quadratic Log Rewrites: Write Amplification in Agent Tooling

## The incident

GitHub issue [#1641 on google-antigravity/antigravity-cli](https://github.com/google-antigravity/antigravity-cli/issues/1641): an AI coding agent's CLI wrote **287 GB** to disk in ~3.5 hours to maintain a log file that was only **25 MB** long. Reproduction evidence from the reporter: sampling file size every 5 ms showed the file falling to zero and climbing back to 25 MB, seven times in six seconds, on the same inode; the process `write_bytes` counter in [`/proc/<pid>/io`](https://man7.org/linux/man-pages/man5/proc_pid_io.5.html) rose 252 MB in ten seconds. Other reports: ~9.6 MB of streamed output caused ~446 MB of physical writes (~46×); on btrfs+zstd/NVMe, ~78% of reported writes actually reached the block device — real flash wear, not page-cache churn.

## The bug shape: Shlemiel the painter, with an SSD

"Read the whole file, append in memory, write the whole file back" makes each update cost the **current file size**, not the new data — the same quadratic as repeated `strcat` in [Joel Spolsky's Shlemiel the painter](https://www.joelonsoftware.com/2001-12-11/back-to-basics/) (2001). Output at rate *r*, rewritten once per second ⇒ total written ≈ *r·t²/2*. At 1 KB/s: ~6.5 GB written in the first hour, ~400 GB over eight hours — while the log itself holds a few dozen useful megabytes.

Related in the same project: issue #1486 measured ~130.8 MB written to a SQLite WAL in ten minutes for a 3.6 MB final database, attributed to 32 KB pages, many small commits, and two low-cardinality indexes whose root pages were rewritten almost every commit. Storage-layer defaults multiply write amplification too.

## Why coding agents make this bug easier to ship

1. **Nobody is watching the terminal.** A human presses Ctrl-C on a runaway `npm run dev`; an agent's backgrounded task keeps producing output nobody reads after the turn ends.
2. **Agents love long-running processes** — dev servers, watchers, test-watch, log tails — the worst case for a quadratic log because they never stop and keep printing.
3. **Progress output is carriage returns.** `\r` redraws are one line to a human, a new event per tick to a naive logger (one report: 237,806 such updates behind a single 38.9 MB log).

The pattern predates agents; what's new is the habitat — tools that run processes nobody watches, write output nobody reads, on hardware whose **TBW (terabytes written) endurance** belongs to the user.

## Checklist for tool authors

1. **Append, don't rewrite:** open logs with `O_APPEND`, write only new bytes.
2. **Cap and truncate deliberately:** keep head+tail of runaway logs, rotate, and expose a setting to cap or disable persistence.
3. **Collapse `\r` updates:** when output goes to a file/model, store the final state of a redrawn line, not every frame.
4. **Measure write amplification like latency:** bytes written ÷ bytes of useful output, via `/proc/<pid>/io` (Linux) or `proc_pid_rusage` (macOS), in a long-running test. Far above 1× needs an explanation.
5. **Clean up orphans:** stop (or flag) background tasks that outlive the turn that started them.
6. **Check storage defaults:** SQLite page size, commit frequency, and low-cardinality indexes can each multiply writes.

As a user of agent CLIs, periodically check the bytes-written counter of their processes; community workaround hooks exist in the issue thread (review before running anything that touches agent config).

## The testing lesson

Correctness tests ("does it produce the right answer") miss this entire class. It needs tests that **run for an hour, count bytes, and look at the disk**.

## References

- Analysis article: [287 GB for a 25 MB Log](https://dev.to/korayyalcin/287-gb-for-a-25-mb-log-the-quadratic-bug-hiding-in-just-write-the-whole-file-4lkn)
- Primary sources: [antigravity-cli issue #1641](https://github.com/google-antigravity/antigravity-cli/issues/1641), [issue #1486](https://github.com/google-antigravity/antigravity-cli/issues/1486), [Hacker News discussion](https://news.ycombinator.com/item?id=50888073)
- [proc_pid_io(5) man page](https://man7.org/linux/man-pages/man5/proc_pid_io.5.html)
- Joel Spolsky, [Back to Basics](https://www.joelonsoftware.com/2001-12-11/back-to-basics/)

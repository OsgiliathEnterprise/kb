---
title: 'Quadratic Log Rewrites: Write Amplification in Agent Tooling'
diataxis: Explanation
domain: developer-tools-practices
topic: io-performance
source: DEV.to Tech News
source_url: https://dev.to/korayyalcin/287-gb-for-a-25-mb-log-the-quadratic-bug-hiding-in-just-write-the-whole-file-4lkn
date: 2026-12-15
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

## Detection and budget gating: writebudget (2026-12-15 update)

The #1641 failure mode is **structurally invisible** to the tools people reach for first: overwriting the same file consumes no new space, so `df`/`du`/`ncdu` show nothing; token dashboards chart tokens, not writes; `iotop` needs root and gives raw counters with no verdict. The [`writebudget`](https://github.com/techdevfun/writebudget) CLI (zero-dependency TypeScript, MIT, from-source install with Node 20+) plus a composite GitHub Action was built specifically to meter, detect and **gate** this pattern:

- **`writebudget scan`** — inventories the usual agent log folders (`~/.gemini`, `~/.claude`, `~/.codex`, `~/.cursor`) and ranks rewrite risk; the GB/hour figure is a labelled hypothetical (cost *if* rewritten once per second). It tells you where to look, it does not prove rewriting.
- **`writebudget watch --match/--pid` (Linux)** — samples `/proc/<pid>/io` (`write_bytes`, `cancelled_write_bytes`, `wchar`) for your own processes without root; reports total written, rate, projected GB/hour, and a **verdict vs your budget** (`PASS`/`OVER`/`REVIEW`/`UNKNOWN`, exit codes 0/1/2, usage errors 64).
- **`writebudget watch --dir`** — polls size/mtime/inode and computes the **amplification ratio**: bytes written per net byte of growth. Append-only ≈ 1×; the rewrite pattern is orders of magnitude higher — demo: *12 MB written to grow a file by 108 bytes, amplification 116515.5×, verdict OVER*.
- **CI gating:**

  ```yaml
  - uses: techdevfun/writebudget@v0.1.0
    with:
      mode: watch-dir
      path: .agent-logs
      seconds: "30"
      budget-mb: "100"
  ```

Honest limits (printed in the tool's own output — a good model for measurement tools): directory watch is a **poll lower bound** with a blind spot — rewrites faster than the poll rate collapse into one event (a 120 KB log at ~500 rewrites/s collapsed to 23 events and PASSed a 5 MB budget; the documented #1641 rate of ~1 rewrite/s is caught with margin, but a directory PASS is not proof). Process watch is the exact-bytes path but is Linux-only; `write_bytes` is bytes sent to the storage layer, **not NAND writes** (page cache, compression, CoW sit between it and SSD wear), so logical `wchar` over budget while `write_bytes` is under gives `REVIEW`, not a clean PASS. No daemon, no history, no alerting at 0.1.0; it measures and gates, it does not cap writes at the kernel level.

Positioning vs incumbents: `pidstat -d` is the closest primitive but has no budget gate/exit-code verdict/amplification concept; `fatrace`/`bpftrace` answer "which file" (and see true block-layer traffic) but need root; `iotop` needs root; token dashboards do not measure disk writes at all.

## The testing lesson

Correctness tests ("does it produce the right answer") miss this entire class. It needs tests that **run for an hour, count bytes, and look at the disk** — or a CI budget gate that fails when the agent blows its write budget.

## References

- Analysis article: [287 GB for a 25 MB Log](https://dev.to/korayyalcin/287-gb-for-a-25-mb-log-the-quadratic-bug-hiding-in-just-write-the-whole-file-4lkn)
- writebudget tooling article: [Your agent rewrote a 25 MB log 287 GB worth. I built a write budget to catch it.](https://dev.to/techdevfun/your-agent-rewrote-a-25-mb-log-287-gb-worth-i-built-a-write-budget-to-catch-it-pnj) — DEV.to, 2026-12-15
- Primary sources: [antigravity-cli issue #1641](https://github.com/google-antigravity/antigravity-cli/issues/1641), [issue #1486](https://github.com/google-antigravity/antigravity-cli/issues/1486), [Hacker News discussion](https://news.ycombinator.com/item?id=50888073)
- [proc_pid_io(5) man page](https://man7.org/linux/man-pages/man5/proc_pid_io.5.html)
- Joel Spolsky, [Back to Basics](https://www.joelonsoftware.com/2001-12-11/back-to-basics/)

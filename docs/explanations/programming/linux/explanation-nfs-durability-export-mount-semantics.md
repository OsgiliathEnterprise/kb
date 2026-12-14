---
title: 'NFS Durability, Availability and Coherence: What exports(5) and nfs(5) Actually
  Decide'
diataxis: Explanation
domain: programming
topic: linux
source: DEV.to Tech News
source_url: https://dev.to/lyraalishaikh/your-nfs-write-is-not-durable-practical-export-and-mount-semantics-on-linux-1em0
date: 2026-12-14
keywords:
- knowledge-base
- linux
- programming
- explanations
---
# NFS Durability, Availability and Coherence: What exports(5) and nfs(5) Actually Decide

A completed `cp` to an NFS mount with exit status 0 does **not** mean the bytes survived a server power loss. Nothing was buggy: an `async` line in `/etc/exports` plus an application that never called `fsync()` is enough. NFS is not "a local filesystem with a longer cable" — it is a protocol with an explicit, often-skipped `COMMIT` step. Durability, availability and coherence are **three separate decisions made in three separate places** (see `nfs-durability-planes.excalidraw`):

| Concern | Decided by | Options |
|---|---|---|
| Durability (bytes on stable storage before reply?) | Server export options | `sync` vs `async`, `wdelay` / `no_wdelay` |
| Availability (client behavior when server dies?) | Client mount options | `hard`, `soft`, `softerr`, `timeo`, `retrans` |
| Coherence (how stale is another client's view?) | Attribute cache + close-to-open | `actimeo`, `noac`, `lookupcache` |

Mount options cannot fix an export that lies about commits — the **server owns that promise**.

## `async` is a promise the server cannot keep

`exports(5)` states bluntly that `async` "allows the NFS server to violate the NFS protocol and reply to requests before any changes made by that request have been committed to stable storage", at the cost that an unclean restart "can cause data to be lost or corrupted".

Key facts:

- `async` is **not the default**. In nfs-utils up to and including 1.0.0 `async` was the default; in every release after 1.0.0, **`sync` is the default** and `async` must be requested explicitly. If your exports file has `async`, someone chose it.
- NFSv3 unstable writes are where the throughput comes from: a client sends `WRITE` with `stable_how = UNSTABLE`, gets an immediate reply, and follows up later with `COMMIT`. `sync` on the export forces the server to commit before replying — slower per request, but the loss window is gone.
- `wdelay` (default) lets the server batch commits when it suspects related writes are coming; `no_wdelay` disables that and has **no effect if `async` is also set**. The sane fast path is `sync` + default `wdelay`.
- Practical rule: `async` is acceptable only for rebuildable data (package cache, scratch build dir, re-downloadable media). Never for databases, VM images, mail spools, or anything a user believes they saved.

## What `fsync()` actually buys

- `write()` on NFS returns when the **client** has accepted the data — not when the server committed it.
- `close()` is not a durability barrier either: it participates in close-to-open consistency (flush dirty pages so the next opener sees them), but "flushed to the server" ≠ "committed to stable storage".
- `fsync(2)` is the barrier: on NFS it makes the client send `COMMIT` for that file and **wait for the server's reply**. `O_SYNC` gives the same guarantee per write at much higher cost.
- Subtlety that breaks "we tested it" stories: **`async` + `fsync()` does not lose data** — COMMIT still forces stable storage. `async` only loses data written-but-never-committed before a crash. The real question is: *does the application call `fsync()` where it claims durability?* `cp` doesn't. Your editor's save doesn't. A shell redirect doesn't. That is why `async` is dangerous in practice even though the protocol has a safe path — the safety depends on code you didn't write.

## `hard`, `soft`, `softerr`, and the `intr` that no longer exists

- Default is `hard`: requests retry indefinitely; processes go to uninterruptible sleep. Looks like a hung server; the alternative is worse.
- `soft` fails after `retrans` retransmissions with `EIO`. `nfs(5)` warns a soft timeout "can cause silent data corruption in certain cases" and should be used "only when client responsiveness is more important than data integrity".
- `softerr` is the newer variant returning `ETIMEDOUT` instead of `EIO` (added upstream in [Linux commit 91a575e1](https://github.com/torvalds/linux/commit/91a575e1a98451d12df713f267a9a210a9e5dcf9), Trond Myklebust, 2019 — first shipped in ~v5.2). It also implies `softreval`.
- Do **not** reach for `soft` to avoid wedged processes. Better design:
  - `x-systemd.automount` — a dead server at boot doesn't block boot;
  - `nofail` — the mount is wanted, not required;
  - keep the mount out of paths unrelated services walk during startup.
- `intr` is dead: `nfs(5)` says it is "provided for backward compatibility" and "ignored after kernel 2.6.25". Modern kernels use killable waits — `SIGKILL` can break a hung NFS operation, ordinary signals cannot. Putting `intr` in fstab today documents a belief, not a behavior.

## The `timeo` and `retrans` arithmetic

- `timeo` is in **deciseconds**, not seconds — the source of many accidental "60-second" timeouts.
- NFS-over-TCP default `timeo=600` → 60 seconds.
- Linear backoff: each retransmission adds `timeo`, capped at 600 seconds total.
- Default `retrans`: 3 for UDP, 2 for TCP. Any `timeo` larger than the default is clamped down to it.

A default hard TCP mount can spend minutes retrying before printing "server not responding" — that is configured patience, not breakage. For failover debugging, `timeo=100,retrans=2` gives a shorter feedback loop at the cost of aggressive error reporting on a slow-but-healthy server. Never "fix" a flaky network with `soft`: fix the network, or accept that hard mounts are supposed to wait.

## The attribute cache is why client B sees stale data

Per `nfs(5)` defaults, every client caches attributes:

- regular files: cached between 3 s and 60 s;
- directories: cached between 30 s and 60 s;
- `actimeo=n` sets all four bounds at once; `noac` disables attribute caching (expensive); `lookupcache` tunes directory-entry caching separately.

So `ls -l` on client B can legitimately show a size/mtime up to a minute old even after client A closed the file. Normal, documented, not a bug — and the reason "shared NFS home directories feel weird" without anything being wrong.

## Decision checklist

1. `grep async /etc/exports*` — if present, justify it against the rebuildability rule.
2. Audit the application: does it `fsync()` where it claims durability? If not, the export must be `sync`.
3. Keep `hard` mounts; use `x-systemd.automount` + `nofail` for boot resilience; `softerr` only when responsiveness beats integrity.
4. Tune `timeo`/`retrans` for feedback-loop length, never for "fixing" a broken network.
5. Set `actimeo` deliberately where multi-client staleness matters; don't reach for `noac` globally.

## References

- [Your NFS Write Is Not Durable: Practical Export and Mount Semantics on Linux — DEV.to](https://dev.to/lyraalishaikh/your-nfs-write-is-not-durable-practical-export-and-mount-semantics-on-linux-1em0)
- [nfs(5) Linux manual page (man7)](https://www.man7.org/linux/man-pages/man5/nfs.5.html)
- [Linux commit 91a575e1 — NFS: Add a mount option "softerr"](https://github.com/torvalds/linux/commit/91a575e1a98451d12df713f267a9a210a9e5dcf9)
- Related in KB: [Benchmarking 10GbE NAS copies with iperf/NFS/rsync](../../../examples/programming/linux/example-10gbe-nas-copy-benchmark-iperf-nfs-cp-rsync.md)

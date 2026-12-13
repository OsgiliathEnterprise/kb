---
title: 'The 600-Second Bug: Why Housekeeping Must Prove a Resource Is Unused Before
  Deleting It'
diataxis: Explanation
domain: backend-engineering
topic: app-server-architecture
source: DEV.to Tech News
source_url: https://dev.to/manpreet_singh_fe2393ed60/the-600-second-bug-how-our-downloader-was-silently-killing-big-downloads-and-the-fix-4mn4
date: 2026-12-04
keywords:
- knowledge-base
- app-server-architecture
- backend-engineering
- explanations
---
# The 600-Second Bug: Why Housekeeping Must Prove a Resource Is Unused Before Deleting It

**TL;DR:** A download service deleted its per-job folders on an unconditional 600-second timer armed at first request. On Linux the open file descriptor kept streaming after deletion, so users saw downloads that "worked" for ten minutes and then failed to resume with `409 File not ready` — because the job's status file had been swept away mid-transfer. The fix: stamp last-served time, stretch the window to 30 minutes, and have the timer re-arm instead of delete when the file was served recently.

![600-second bug timeline](explanation-cleanup-timer-deleting-active-download-jobs.svg)

## The architecture

Every download runs as a **job**: the server fetches the source video, prepares it in a job folder, and serves the finished file from that folder. A small status file in the folder tells the server the job exists. To keep disk usage bounded (and to honestly claim "we store nothing"), a cleanup timer deletes each job folder after the file is served. Both parts are by design.

The bug was **how the timer was armed**: on the first request for a file, the code started a 600-second countdown to delete the *entire* job folder — unconditionally, without checking whether a transfer was still running.

## Why the failure looked nothing like the cause

This is the instructive part. Ten minutes into any large download, the folder vanished mid-stream: video file and status file alike. Yet the user's download **did not stop at t=600s**. On Linux, an already-open file keeps streaming even after its directory entry is deleted — the inode lives on until the last fd closes. The transfer continued until it broke for an unrelated reason (a network timeout of its own).

The moment the user tried to resume, the server looked up the job, found no status file, and answered `409 File not ready`. Resume itself was never broken — *the thing resume needed to find had been deleted by housekeeping*. The error pointed at readiness; the cause was deletion. Nothing in any log line said "we deleted your file while you were downloading it."

## The fix

Small and specific:

1. **Serving a file now stamps the job with its last-served time.**
2. **The cleanup window is stretched to 30 minutes** — long enough for multi-gigabyte files on slow connections.
3. **When the timer fires, it checks the stamp:** if the file was served recently, the timer quietly re-arms instead of deleting. A folder only disappears once it has genuinely been untouched for the full window.

Privacy behavior is unchanged: files still delete themselves — they just no longer disappear out from under an active downloader.

## How the fix was proven (not spot-checked)

The author re-ran the exact failing job through the public site — same 4.1 GB video, same quality, same mode — then throttled their own download to ~250 KB/s so it would still be running long past the old kill point:

- At t=600 s (where the old code deleted everything): job folder intact, status file intact, all **4,132,314,380 bytes** still streaming.
- Let it run to 304 MB, cut the connection on purpose, resumed with a range request: server answered with correct partial content; the resumed megabyte matched the server's copy **byte for byte**.
- Finished the download slowly across two more resumes; the assembled file's checksum was **identical** to the server's original. All 4.1 GB, bit for bit.

## Two honest caveats from the postmortem

1. The 600-second timer wasn't the only wall: a single transfer on this server setup also has its own time limit. For multi-gigabyte files on slow connections, **range-request resume is not a luxury — it is the mechanism that makes the download possible at all**, which is exactly why breaking it mattered so much.
2. This class of bug is invisible to the person who writes it. Every small and medium download finished inside ten minutes, so daily automated tests passed and the site looked healthy. Only a real user, on a real phone, pulling a genuinely big file, stood in the blast radius.

## Generalizable lessons

- **Never let housekeeping delete something without asking whether it is still in use — and make timers prove it before they fire.** A "last used" stamp checked at fire time (re-arm vs delete) is the minimal correct pattern for any cleanup job: temp dirs, job folders, cache entries, expired sessions.
- **Deleted ≠ gone on Linux.** Open fds keep streaming after directory deletion; this masks destructive bugs until a resume/reopen fails. Conversely, it means "the file still works" is not evidence the metadata is intact.
- **Long-tail timing bugs escape short-lived test traffic.** If your cleanup window is W seconds, your tests need at least one transfer that outlives W — throttled if necessary.
- **Error messages describe the lookup, not the cause.** `409 File not ready` was true but misleading; the postmortem value came from reconstructing *when* the status file disappeared relative to the transfer.

## Related KB notes

- [Making Big Downloads Resumable in Firefox: The network.http.response.timeout Fix](../../../how-to/developertoolspractices/browserinternals/howto-resumable-downloads-firefox-response-timeout.md) — the browser-side twin of this problem: a 300 s response timeout that interferes with resuming big downloads.

## References

- [The 600-second bug: how our downloader was silently killing big downloads, and the fix](https://dev.to/manpreet_singh_fe2393ed60/the-600-second-bug-how-our-downloader-was-silently-killing-big-downloads-and-the-fix-4mn4) (DEV.to, source article)

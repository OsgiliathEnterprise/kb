---
title: 'dav1d 1.6.0 Concorde: Lock-Free Scheduling and Two-Pass AV1 Decoding'
diataxis: Explanation
domain: programming
topic: video-encoding
source: HackerNews
source_url: https://jbkempf.com/blog/2026/dav1d-1.6.0/
date: '2026-12-27'
keywords:
- knowledge-base
- video-encoding
- programming
- explanations
---
# dav1d 1.6.0 Concorde

dav1d 1.6.0 is technically substantive: its main changes reduce thread-pool synchronization, move loop-filter work out of the serial entropy-decoding pass, and shrink per-block metadata.

## Mostly lock-free thread scheduling

The scheduler wakes a thread only when work exists, keeps pending tasks in a lock-free stack, removes the per-frame mutex, and makes memory ordering explicit. The authors report 20 times fewer context switches with 64 threads. On their 1080p measurements, decoding was about 12% faster with 32 threads and 40% faster with 64 threads; 4–8 thread cases gained 2–3%. These are workload- and hardware-dependent measurements, not universal guarantees.

![dav1d frame threading before and after moving loop-filter masks](dav1d-1-6-concorde-threading.svg)

## Why the two-pass change helps

Frame-threaded decoding has two passes:

1. **Entropy decoding** reads block information and depends on the previous frame, making it nearly serial.
2. **Reconstruction** creates pixels and can run across many frames concurrently.

In 1.5.5, loop-filter masks were created during the first pass, delaying the next frame. In 1.6.0 they are created in the second pass, allowing the next frame to start earlier. The release also fixes rare scheduler stalls and deadlocks.

## Memory and architecture work

Per-block metadata is packed into 8-, 16-, or 24-byte representations instead of retaining one full structure for every 4×4 block. The metadata buffer is four times smaller; measured peak-memory reductions were 6–17% at 1080p, with a further 2–3% speed gain attributed to fewer cache misses on a Ryzen 7950X.

Other changes include removing slow AVX2 gathers from film grain, prefetching reference frames for 10-bit motion compensation on in-order ARM64 cores, skipping unused CDEF/loop-filter work, correcting spatial-layer output, reporting decoding errors, fixing a 32-bit x86 crash, and adding `dav1d --help`.

## References

- [VideoLAN: dav1d 1.6.0 Concorde](https://jbkempf.com/blog/2026/dav1d-1.6.0/)
- [dav1d NEWS and change list](https://code.videolan.org/videolan/dav1d/-/blob/master/NEWS)

---
title: Extendible versus linear hashing for growing database indexes
diataxis: Explanation
domain: programming
topic: databases
source: DEV.to Tech News
source_url: https://dev.to/binarydose/how-databases-grow-hash-indexes-without-rebuilding-everything-extendible-vs-linear-hashing-15k0
date: '2026-12-29'
keywords:
- knowledge-base
- databases
- programming
- explanations
---
# Extendible versus linear hashing for growing database indexes

Static hashing maps a key directly to a fixed bucket, commonly with `h(k) = k mod M`. Growth causes overflow chains and can turn expected constant-time lookups into scans of overflow pages. Extendible and linear hashing grow by splitting selected buckets instead of rebuilding the entire index.

## Extendible hashing: directory plus local depths

Extendible hashing keeps an in-memory pointer directory indexed by the top `GD` bits of the hash. A directory with `GD = 2` has four slots. Each disk bucket has a local depth `LD` and is referenced by `2^(GD - LD)` directory entries.

When a bucket overflows:

- If `LD < GD`, split only that bucket, increment `LD`, and redirect half of its directory pointers. The directory does not double.
- If `LD == GD`, double the directory, increment `GD`, copy the pointers in memory, and then split the bucket. Other disk pages remain untouched.

The directory therefore absorbs some growth in memory while bucket splitting remains localized.

![Diagram 1 — explanation-extendible-vs-linear-hashing](explanation-extendible-vs-linear-hashing-excalidraw-1.svg)

## Linear hashing: sequential split pointer

Linear hashing removes the pointer directory. A single split pointer `p` advances through bucket numbers `0, 1, 2, ...` as buckets are split. The hash function changes gradually from `h_i(k) = k mod (2^i * N)` to the next level instead of doubling the entire directory at once.

This produces smoother, predictable growth but can leave short temporary overflow chains while later buckets await splitting.

## Practical trade-off

| Property | Extendible hashing | Linear hashing |
|---|---|---|
| Directory | `2^GD` pointer slots in memory | None |
| Growth | Directory doubles when `LD == GD` | Sequential bucket splits |
| Overflow behavior | Usually localized splits; collision skew can still chain | Short temporary chains possible |
| Memory trade-off | More directory metadata | Less directory metadata |

The important distinction is not just “directory versus no directory.” Extendible hashing uses global and local depths to decide whether a split requires directory growth; linear hashing uses a sequential split pointer to control which bucket is divided next.

## References

- [Original DEV.to explanation — Extendible vs linear hashing](https://dev.to/binarydose/how-databases-grow-hash-indexes-without-rebuilding-everything-extendible-vs-linear-hashing-15k0)
- [Binary Dose hashing chapter with insertion traces and diagrams](https://binarydose.in/coredose/dbms/chapter-10/static-vs-dynamic-hashing-extendible-and-linear)

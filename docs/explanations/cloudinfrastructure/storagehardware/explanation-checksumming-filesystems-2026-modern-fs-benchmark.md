---
title: 'Checksums Won: Btrfs, bcachefs, OpenZFS, XFS, NTFS and ReFS Compared (modern-fs-benchmark,
  Late 2026)'
diataxis: Explanation
domain: cloud-infrastructure
topic: storage-hardware
source: HackerNews
source_url: https://www.padoka.org/2026/09/25/checksums-won-btrfs-bcachefs-openzfs-xfs-ntfs-and-refs-in-late-2026/
date: 2026-12-14
keywords:
- knowledge-base
- storage-hardware
- cloud-infrastructure
- explanations
---
# Checksums Won: Btrfs, bcachefs, OpenZFS, XFS, NTFS and ReFS Compared (modern-fs-benchmark, Late 2026)

Bartosz Fenski's [modern-fs-benchmark](https://bartosz.fenski.pl/modern-fs-benchmark/) measures what copy-on-write filesystems are actually deployed for — redundancy layouts, snapshot aging, compression, reflinks, fsync tail latency, rebuilds, full disks, and **what happens when a disk silently returns garbage** — instead of the usual single-disk fio speed contest.

**Headline result: checksums won.** On the HDD array, every checksumming filesystem (Btrfs, bcachefs, OpenZFS) kept the test file intact after injected silent corruption, 3/3 runs. XFS and ext4 on md/LVM RAID handed back corrupted data with a **zero exit code, every single time**. And the feared "checksum tax" is mostly mythical: on HDDs, ZFS and bcachefs did **3–13× the fsync'd random writes** of XFS and Btrfs.

## Capability matrix (condensed, versions as of Sep 2026)

| | Btrfs | bcachefs | OpenZFS | XFS | NTFS | ReFS |
|---|---|---|---|---|---|---|
| Checksums | data+meta | data+meta | data+meta | metadata only | none (fix-ups only) | meta always, data optional |
| Repair from redundancy | yes (DUP/RAID1/10/56) | yes (replicas/EC) | yes | no | no | yes w/ Storage Spaces |
| Compression | zlib/lzo/zstd | lz4/gzip/zstd | lz4/zstd/gzip | none | LZNT1/WOF | LZ4/zstd (Server 2025) |
| Encryption | none (LUKS) | ChaCha20-Poly1305 | AES-256-GCM per dataset | none (LUKS) | EFS/BitLocker | BitLocker/EFS |
| Snapshots | subvol + send/receive | subvol | snap/clone/send-receive | none (LVM) | VSS | per-file (Server 2022+) |
| RAID/pooling | 0/1/10; 5/6 unstable | replicas, erasure coding | RAIDZ1–3, dRAID | none (md/LVM) | none | Storage Spaces/S2D |
| Tiering | no | built in | ARC/L2ARC/SLOG/special | no | no | MAP (S2D) |
| Delivery | in-kernel GPLv2 | **DKMS only** (out of mainline at 6.18; stable since Jun 2026) | CDDL module | in-kernel GPLv2 | proprietary + new Linux driver ("ntfs resurrection", 7.1+) | Windows only; boot = preview |

## Benchmark highlights (NVMe / HDD, two-copy layouts)

| Metric | Btrfs raid1 | bcachefs 2-replica | ZFS mirror | XFS md-raid10 |
|---|---|---|---|---|
| 4k write+fsync, IOPS | 2,009 / 156 | 2,709 / 920 | **8,797 / 1,222** | 2,002 / 306 |
| fsync p99 | 9.5 ms / 401 ms | 10.3 ms / 54 ms | **2.7 ms / 57 ms** | 11.2 ms / 103 ms |
| Small-op p99 during big streaming write | 44 ms / 7.1 s | 259 ms / 1.1 s | 33 ms / 1.7 s | 32 ms / 0.98 s |
| Delete 500 snapshots | **0.09 s / 2.5 s** | 21 s / 149 s | 1.1 s / 3.2 s | n/a |
| Overwrite kept as snapshots pile up | 116% / 91% (100) | 96% / 87% (100) | 57% / 70% (10) | n/a |
| Scrub | 1 s / 50 s | 8 s / 66 s | 6 s / 59 s | 167 s / 167 s |
| Intact after injected corruption | 3/3 / 3/3 | 3/3 / 3/3 | 3/3 / 3/3 | luck / **0/3** |

Interpretation notes: ZFS's huge HDD random-read number is an artifact (128K recordsize + 2 GiB file fits in ARC; with `recordsize=8k` it matches everyone at ~223 IOPS). Btrfs dominates snapshot lifecycle; ZFS dominates sync-write latency (SLOG-friendly design); bcachefs dominates HDD multi-thread throughput and built-in tiering (883/1,431 MiB/s seq, fsync p99 33 ms vs Btrfs+dm-cache's 152 ms).

## Picks by use case

| Use | Pick |
|---|---|
| HDD NAS/server | OpenZFS (tune recordsize; special vdev for sync-heavy) |
| Linux desktop/root | Btrfs |
| SSD+HDD tiered, experimental | bcachefs (with backups) or ZFS + special vdev |
| Databases / max NVMe throughput | XFS (integrity via app/replication) |
| Windows client / dual-boot / USB | NTFS |
| Windows Server VMs & backup | ReFS on Storage Spaces |

## Context events of 2026

bcachefs left the mainline kernel at 6.18 and dropped its experimental label (June); Btrfs spent Linux 7.2/7.3 on performance; OpenZFS 2.4 added intent-log-on-special-vdev and default quotas (AnyRAID in 2.5); XFS gained an autonomous self-healing daemon; Linux merged a new full-write NTFS driver; Windows Server finally allows booting from ReFS (preview).

## References

- [Checksums Won — Padoka.org](https://www.padoka.org/2026/09/25/checksums-won-btrfs-bcachefs-openzfs-xfs-ntfs-and-refs-in-late-2026/)
- [modern-fs-benchmark dashboards](https://bartosz.fenski.pl/modern-fs-benchmark/), [raw data on GitHub](https://github.com/fenio/modern-fs-benchmark)
- [HN discussion](https://news.ycombinator.com/item?id=49768833)
- Related in KB: [explanation-smr-vs-cmr-hard-drives.md](explanation-smr-vs-cmr-hard-drives.md)

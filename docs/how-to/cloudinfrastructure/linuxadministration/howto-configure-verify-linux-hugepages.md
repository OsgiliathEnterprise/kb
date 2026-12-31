---
title: Configure and Verify Linux HugePages for HPC Workloads
diataxis: How-to Guide
domain: cloud-infrastructure
topic: linux-administration
source: DEV.to Tech News
source_url: https://dev.to/zubairakbar/hugepages-and-transparent-hugepages-optimizing-memory-management-for-hpc-workloads-176k
date: '2026-12-30'
keywords:
- knowledge-base
- linux-administration
- cloud-infrastructure
- how-to
---
# Configure and Verify Linux HugePages for HPC Workloads

HugePages can reduce page-table overhead and TLB pressure for workloads that repeatedly access large memory regions. They do not increase memory bandwidth or fix NUMA locality automatically.

![HugePages and TLB coverage](hugepages-tlb-coverage.svg)

## Procedure

1. **Inspect the current configuration.**

   ```bash
   grep -i huge /proc/meminfo
   sysctl vm.nr_hugepages
   ```

   Check `HugePages_Total`, `HugePages_Free`, `HugePages_Rsvd`, `HugePages_Surp`, `Hugepagesize`, and `AnonHugePages`.

2. **Reserve static 2 MiB HugePages when the workload justifies them.** The article's example reserves 512 pages, or 1 GiB:

   ```bash
   sysctl -w vm.nr_hugepages=512
   ```

   This changes runtime state and requires suitable privileges and physical memory. Persist the setting in `/etc/sysctl.d/90-hugepages.conf` with `vm.nr_hugepages = 512`, then run `sysctl --system` if that is the chosen change-management process.

3. **Verify actual allocation rather than trusting the requested value.** Fragmentation can prevent all requested pages from being reserved. Repeat `grep -i huge /proc/meminfo` and check the application's allocation behavior.

4. **Inspect NUMA placement.** On multi-socket systems, check each node's `hugepages-2048kB/nr_hugepages` and `free_hugepages` under `/sys/devices/system/node/`. Remote memory allocation can erase the expected benefit.

5. **Evaluate Transparent HugePages separately.** Inspect `/sys/kernel/mm/transparent_hugepage/enabled`; modes such as `always`, `madvise`, and `never` have different latency and compaction implications.

6. **Benchmark before rollout.** Compare standard pages and HugePages for throughput, tail latency, memory utilization, and application support. On shared Slurm nodes, define how hugepage reservations are allocated between jobs.

## Kernel-level verification details

The kernel documentation adds three important checks:

- `HugePages_Rsvd` counts pages reserved but not yet allocated; `HugePages_Surp` counts pages above `vm.nr_hugepages`, with overcommit controlled by `vm.nr_overcommit_hugepages`.
- `Hugetlb` reports memory consumed by huge pages of all sizes, while `Hugepagesize` is the default size; use `/sys/kernel/mm/hugepages` for per-size detail.
- Huge pages are reserved in the kernel and cannot be swapped out. For critical HPC nodes, boot-time `hugepages=N` reservation is the kernel's recommended way to avoid fragmentation-related allocation failure; `hugepagesz=2M hugepages=512` explicitly selects 2 MiB pages where supported.

## References

- [Original article: HugePages and Transparent HugePages for HPC Workloads](https://dev.to/zubairakbar/hugepages-and-transparent-hugepages-optimizing-memory-management-for-hpc-workloads-176k)
- [Linux kernel HugeTLB page documentation](https://docs.kernel.org/admin-guide/mm/hugetlbpage.html)

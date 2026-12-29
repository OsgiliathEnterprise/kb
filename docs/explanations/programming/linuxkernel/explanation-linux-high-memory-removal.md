---
title: Progress in the slow removal of high memory
diataxis: Explanation
domain: programming
topic: linux-kernel
source: LWN.net
source_url: https://lwn.net/Articles/1111617/
date: '2026-12-29'
keywords:
- knowledge-base
- linux-kernel
- programming
- explanations
---
# Progress in the slow removal of high memory

The article describes a multi-year effort to remove Linux **high memory** support. On 32-bit systems, the kernel's direct map can cover only part of physical RAM. Memory outside that map must be temporarily mapped and unmapped when kernel code needs it, adding complexity throughout architecture-independent memory-management code. 64-bit systems have enough address space for the direct map and do not use high memory, but kernel code still has to be written with the concept in mind.

## Why high memory existed

A simplified 32-bit layout gives user space 3 GB and kernel space 1 GB. After reserving part of kernel space for the vmalloc area, less than 1 GB of physical memory could be managed directly. Moving `PAGE_OFFSET` to `0x80000000` (`VMSPLIT_2G`) increases the kernel's range to nearly 2 GB but leaves user processes only 2 GB of virtual address space.

The alternative was **high memory**: the lowest physical range remains directly mapped, while the rest is not. A kernel operation that encounters such a page must map it into kernel address space and unmap it afterward. Page tables in high memory were one way to reduce pressure on low memory, but they also made memory management more complicated.

## What the 2026 patch series changes

LWN reports that Arnd Bergmann's patch series takes several steps toward removal:

- Remove support for storing page tables in high memory.
- Extend `VMSPLIT_2G_OPT`, which sets `PAGE_OFFSET` to `0x70000000`, to Arm. On systems where it is usable, it becomes the default; others retain `VMSPLIT_2G`. This can support a full 2 GB of physical RAM without high memory, at the cost of leaving user processes a little below 2 GB of virtual address space.
- The option is not usable on every system: some require the user/kernel split to be aligned to 1 GB.

The article warns about regressions from changed defaults, particularly device drivers with incorrect DMA masks and applications needing a large virtual address space. Bergmann says the previous behavior remains selectable with `CONFIG_EXPERT=y` as a fallback.

For a running kernel, inspect the available configuration rather than assuming a particular symbol is enabled:

```bash
grep -E 'CONFIG_(HIGHMEM|VMSPLIT_2G|VMSPLIT_2G_OPT)=' \
  /boot/config-$(uname -r) 2>/dev/null || true
```

The config path and available symbols are distribution- and kernel-dependent.

## Later removal stages and status caveats

The cover letter describes later stages: change most allocations using `__GFP_HIGHMEM` so they stay in low memory, while user-space pages and a few kernel allocations continue to permit high memory. Eventually, high memory could remain usable only through facilities such as zswap or zram. Complete removal of memory outside the direct map may have to wait for the end of 32-bit support; LWN gives no firm date.

**Status is time-sensitive.** At publication, the series had not yet entered `linux-next`, so LWN did not know whether it would be merged during the 7.5 development cycle. Do not treat this article as proof that the changes are in a released kernel; check the target kernel's configuration and release notes.

## References

- [LWN: Progress in the slow removal of high memory](https://lwn.net/Articles/1111617/)
- [Patch series discussed by LWN](https://lwn.net/ml/all/20261116124832.662455-1-arnd@kernel.org)
- [Linus Torvalds on removing HIGHMEM](https://lwn.net/ml/all/CAHk-=wjGXBnme-N+HvbzHH40ftb7Suc=kZVT5cuintQWyMHJ7Q@mail.gmail.com)
- [Kernel documentation: zswap](https://docs.kernel.org/admin-guide/mm/zswap.html)
- [Kernel documentation: zram](https://docs.kernel.org/admin-guide/blockdev/zram.html)

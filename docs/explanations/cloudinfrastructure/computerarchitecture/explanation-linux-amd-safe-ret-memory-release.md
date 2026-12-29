---
title: Why Linux Can Release AMD Memory Faster with Safe RET Enabled
diataxis: Explanation
domain: cloud-infrastructure
topic: computer-architecture
source: Developpez / Linux kernel tip
source_url: https://linux.developpez.com/actu/390574/Les-anciens-processeurs-AMD-Zen-1-a-Zen-4-gagneront-en-performances-grace-a-la-suppression-de-67-lignes-de-code-Linux-avec-des-operations-memoire-jusqu-a-8-pourcent-plus-rapides-sans-code-supplementaire/
date: 2026-12-28
keywords:
- knowledge-base
- computer-architecture
- cloud-infrastructure
- explanations
---
# Why Linux Can Release AMD Memory Faster with Safe RET Enabled

The kernel tip commit **“x86/mm: Remove the zapped-entry checks”** removes **67 lines** across five files. The change targets empty warning helpers that remain on x86 memory-zapping paths when `CONFIG_DEBUG_VM` is disabled.

## Mechanism

`zapping` a range calls `arch_check_zapped_pte()` for batches of small pages and related PMD/PUD helpers for huge leaves. Without `CONFIG_DEBUG_VM`, the helpers are empty because they only contain `VM_WARN_ON_ONCE`, but the function calls remain.

On affected AMD systems, Linux's **SRSO / Safe RET** mitigation deliberately redirects function returns, making those otherwise empty calls expensive through branch misprediction. Removing the checks and callers eliminates one branch miss per small page in the measured configuration. The kernel commit states that the existing x86 helpers already prevent the warning condition; this is not a recommendation to disable Safe RET.

## Measured results

The commit reports a KVM guest on Zen 4 with Safe RET:

- `MADV_DONTNEED` on 1 GiB anonymous memory: **6% faster**.
- The same operation on shared memory (`shmem`): **8% faster**.
- `munmap()`: **5% faster**.
- Transparent Huge Pages: unchanged.
- Without Safe RET, the difference was within noise.

These numbers apply to memory release, not general application or gaming performance. The secondary report provides no equivalent measurements for Zen, Zen 2, or Zen 3.

## Check exposure

Inspect the kernel's vulnerability status:

```bash
cat /sys/devices/system/cpu/vulnerabilities/spec_rstack_overflow
```

A response containing `Mitigation: Safe RET` indicates the condition described by the commit. `Not affected` or a disabled mitigation does not offer the same benefit. Do not disable Safe RET to obtain the performance gain; the commit's improvement depends on removing redundant checks while retaining the mitigation.

## References

- [Linux kernel tip: x86/mm — Remove the zapped-entry checks](https://lore.kernel.org/lkml/179553726868.92412.3995327713375553041.tip-bot2@tip-bot2/)
- [Developpez: AMD Zen 1–4 memory-release performance](https://linux.developpez.com/actu/390574/)

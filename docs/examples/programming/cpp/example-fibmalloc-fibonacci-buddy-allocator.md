---
title: 'fibmalloc in Practice: A Fibonacci-Buddy, Header-Only C++23 Allocator with
  Predictable Latency'
diataxis: Example
domain: programming
topic: cpp
source: HackerNews
source_url: https://github.com/rfgplk/fibmalloc
date: 2026-12-16
keywords:
- knowledge-base
- cpp
- programming
- examples
---
# fibmalloc in Practice: A Fibonacci-Buddy, Header-Only C++23 Allocator with Predictable Latency

**fibmalloc** (MIT, header-only C++23, builds on the *micron* core library) targets game engines, servers and compute workers with predictable memory demand. It keeps the `abc` C++ API, weak C symbols and `__boot_abcmalloc` boot hook of **abcmalloc**, but swaps abcmalloc's TLSF + binary-buddy scheme for **per-worker size-class runs + a Fibonacci buddy allocator** for page-sized grants.

## The allocation strategy (three tiers)

| Request size | Strategy |
|---|---|
| Below 4 KiB | Fixed-stride slots in a size-class run (25 classes, up to 48 cached released slots/worker by default) |
| 4 KiB – ordinary limit | Smallest sufficient **Fibonacci rank** |
| Above ordinary limit | Dedicated, demand-paged mapping |

Each worker owns windows described by a **compile-time Fibonacci forest**: a block splits into two smaller Fibonacci blocks; when both siblings are free they coalesce into the parent. Latency predictability comes from **write-prefaulting**: a window is published only after all usable pages have been first-written (`MADV_POPULATE_WRITE` on modern Linux, explicit writes otherwise), so allocation never pays synchronous page faults — except an unexpected request that exhausts its rank.

## Minimal C++ example

```cpp
#include <fibmalloc.hpp>

int main()
{
  auto *p = abc::alloc(128);
  if ( !p ) return 1;
  p[127] = 42;
  abc::dealloc(p);   // pair abc::alloc with abc::dealloc
  return 0;
}
```

```bash
# compile-time config BEFORE the include (apply to ALL TUs with inline allocator code)
# #define FIBMALLOC_WORKERS 8
# #define FIBMALLOC_BYTES_PER_WORKER (16u << 20)   # 16 MiB prefaulted working set
# #define FIBMALLOC_CLASS_DEMAND {0, 1536, 512}    # slots for 32B and 64B objects
g++ -std=c++23 -O2 -pthread -DABCMALLOC_DISABLE -I"$prefix/include" example.cpp -o example
```

`-DABCMALLOC_DISABLE` keeps host `malloc`/`free` in place (explicit `abc::` only). Omit it to also export the weak C symbols — then choose exactly one provider per process; fibmalloc and abcmalloc export the same names.

## Build & drop-in libc replacement

```bash
git clone --depth=1 --branch release https://github.com/rfgplk/fibmalloc.git && cd fibmalloc
python3 scripts/standalone.py                      # or: ninja standalone
prefix="$PWD/.build/standalone"                    # include/fibmalloc.hpp, lib/libfibmalloc.{so,a}

# intercept an existing dynamically-linked program
LD_PRELOAD="$prefix/lib/libfibmalloc.so" ./your_program
```

Gotchas documented by the project: **no glibc `malloc_usable_size`** (use `abc::musage()` for mapped capacity; check other allocator entry points before preloading), leave interposition to the sanitizer under heap sanitizers, and keep each allocation with its allocator. The headers enforce `MICRON_ABI == 9` at compile time; cross builds (amd64, i386, ARMv7, AArch64) can be headers-only plus your target compiler, with `scripts/freestanding.py` listing flags/startup asm/QEMU commands for `-ffreestanding -nostdlib` builds.

## Deterministic startup & tuning knobs

- Call `abc::__boot_abcmalloc()` per worker at startup so first-use work happens during boot. Without config, an amd64 worker prefaults a 64 KiB window, growing 256 KiB → 1 MiB → 2 MiB; a byte budget or class demand selects 2 MiB windows immediately (64 KiB first window on AArch64 for micron's 64 KiB page setting).
- Cross-thread frees post to a **64-entry owner inbox** (bitmap overflow into the run; owner drains ≤64 items per pass).
- Guard pages + out-of-band metadata: temporal allocation (`launder`), retirement (`retire`), read-only windows (`freeze_sheet`). On guarded x86-64, live flags cost 65,408 B of side metadata per window.
- Heap inspection without a debugger: a read-only version-2 `FIBI` descriptor is published in the `.micron.fibmalloc` ELF section (offsets for per-slot liveness, runs, windows, dedicated mappings).
- Key compile-time switches (must be identical across all allocator TUs):

```
-DFIBMALLOC_RUN_BATCH=1        # bitmap free-cache over up to 64 slots/run
-DFIBMALLOC_SUBTREE_RECLAIM=1  # reclaim empty Fibonacci subtree when a live run blocks window reclaim
-DFIBMALLOC_RUN_HINT_COUNT=1024  # direct-mapped page→run hints (1024 = +12 KiB/shard, fewer collisions)
-DFIBMALLOC_RETAIN_BYTES_PER_WORKER=33554432u  # extra retained full windows (default 24 MiB amd64)
```

Validation is unusually thorough: `ninja abi / check / soak / cross / freestanding / bench` targets, including four 65,536,000-operation soaks across ten random seeds and pinned-comparator benchmark pairs against abcmalloc (guarded runner needs cgroup v2 + `flock`).

## When this shape of allocator fits

Prefer it when allocation latency tails matter and the working set is roughly known (engine boot budgets, per-worker arenas); classical malloc remains better for heterogeneous, unpredictable workloads. Compare with `../cpp/Cpp-Memory-Model/` notes for the concurrency context and `../../developer-tools-practices/io-performance/` for the same "prefault before publishing" idea applied to I/O.

## References

- [rfgplk/fibmalloc on GitHub](https://github.com/rfgplk/fibmalloc) (primary source: README with build, API, design, test matrix)
- [micron.cpp (core library, Boost-licensed)](https://github.com/rfgplk/micron.cpp)
- [abcmalloc (predecessor, TLSF + binary buddy)](https://github.com/rfgplk/abcmalloc)
- [madvise(2) MADV_POPULATE_WRITE](https://man7.org/linux/man-pages/man2/madvise.2.html)

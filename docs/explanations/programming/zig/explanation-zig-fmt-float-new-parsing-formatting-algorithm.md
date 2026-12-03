---
title: 'Zig''s New Float Parsing/Formatting Engine (std.fmt.float, PR #37793): ~2x
  Faster Format, ~9000x Faster f128 Parse'
diataxis: Explanation
domain: programming
topic: zig
source: HackerNews
source_url: https://codeberg.org/ziglang/zig/pulls/37793
date: 2026-12-03
keywords:
- knowledge-base
- zig
- programming
- explanations
---
# Zig's New Float Parsing/Formatting Engine (std.fmt.float, PR #37793)

Zig merged a new floating-point formatting/parsing algorithm into `std.fmt` on **2026-12-02** ([PR #37793](https://codeberg.org/ziglang/zig/pulls/37793), by Marc Tiehuis, merged by Andrew Kelley). It implements the algorithms from [research.swtch.com/fp](https://research.swtch.com/fp) (the same research behind Ryū/Dragonbox-style shortest-round-trip formatting), extended to **arbitrary float types** — not just f64 — and kept API-compatible with the old `std.fmt.float`. The author calls it **fp**.

## Architecture: two backing engines

Like the previous implementation, fp uses a dual-engine design: every float type of 64 bits or smaller is backed by the **64-bit engine**; larger types (f80, f128, and arbitrary-precision floats) use the **128-bit engine**. Compact lookup tables are used for small optimization modes on the f64 engine; the f128 engine always uses compact tables.

## Performance (AMD Ryzen 5 5600X, ReleaseFast)

Shortest-round-trip formatting of f64:

| impl | format | parse |
| --- | --- | --- |
| **fp** | **14.49 ns** | **16.50 ns** |
| std (old) | 28.64 ns | 19.09 ns |
| zmij | 16.51 ns | — |

Fixed-precision f64: fp formats in **14.34 ns** vs std's 31.76 ns. The headline win is large-float parsing, where the old code fell back to a slow big-int path:

| type | fp parse | std parse |
| --- | --- | --- |
| f128 | **120.47 ns** | 1,117,267 ns (~9,300× slower) |

Overall positioning from the PR: fp is **~2× faster than Ryū for formatting**, **10–20% faster than Eisel-Lemire**, and broadly on par with [zmij](https://github.com/vitaut/zmij) (the generally fastest known formatter). The author prefers fp's primitives because the *same* primitives serve both formatting and parsing.

Reproduce from the [zig-fp repo](https://codeberg.org/tiehuis/zig-fp):

```shell
zig build perf -Doptimize=ReleaseFast -- --seed=0          # shortest f64
zig build perf -Doptimize=ReleaseFast -- --precision=10    # fixed precision
zig build perf -Doptimize=ReleaseFast -- --type=f128       # large floats
```

## Binary size

| engine | mode | fp | std (old) |
| --- | --- | --- | --- |
| f64 | small / fast | 10.6 KiB / 23.2 KiB | 30.4 KiB / 45.4 KiB |
| f128 | small / fast | 20.9 KiB / 24.4 KiB | 30.8 KiB / 43.1 KiB |

## Notable new feature: full-precision output

`{d.N}` with a large N now prints the **exact** decimal expansion of the stored binary value instead of the old rounded look:

```zig
std.debug.format("{d.50}\n", .@as(f64, 123.1));
// std (old): 123.10000000000000000000000000000000000000000000000000
// fp:        123.09999999999999431565811391919851303100585937500000
```

This uses a new representation of the fallback big-integer library (table-driven alternatives like [floff](https://github.com/jk-jeon/floff) were evaluated and rejected).

## Why it matters

Float formatting/parsing sits on hot paths (JSON, CSV, logs, serialization), so ~2× formatting speed and a three-order-of-magnitude f128 parse fix are meaningful for any Zig service that moves numbers in text form. It also closes the "arbitrary float type" gap: user-defined float types now get the fast path instead of the big-int fallback.

## References

- [std.fmt.float: new floating-point formatting/parsing algorithm — ziglang/zig PR #37793 (Codeberg, merged 2026-12-02)](https://codeberg.org/ziglang/zig/pulls/37793)
- [The underlying algorithms (research.swtch.com/fp)](https://research.swtch.com/fp)
- [zig-fp development repo with measurements](https://codeberg.org/tiehuis/zig-fp)
- [zmij — fastest-known float formatting implementation](https://github.com/vitaut/zmij)

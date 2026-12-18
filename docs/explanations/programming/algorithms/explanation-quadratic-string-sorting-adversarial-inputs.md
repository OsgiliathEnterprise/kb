---
title: 'Quadratic String Sorting: Adversarial Inputs for libstdc++, libc++ and Rust
  sort_unstable'
diataxis: Explanation
domain: programming
topic: algorithms
source: HackerNews
source_url: https://github.com/tczajka/slow-sort
date: 2026-12-18
keywords:
- knowledge-base
- algorithms
- programming
- explanations
---
# Quadratic String Sorting: Adversarial Inputs for libstdc++, libc++ and Rust `sort_unstable`

Sorting 100 MB of short strings lexicographically should take seconds. The `slow-sort` repository constructs input files that *look utterly ordinary* yet make the standard in-memory sorters of GCC, Clang and Rust degrade to **hours** — while GNU `sort` (a different algorithm family, external merge sort) still finishes in seconds.

## Measured results (single CPU, 100 MB input)

| Sorter | Time on its adversarial file | Time on random baseline |
| --- | --- | --- |
| GNU `sort --parallel=1` | 21 s (3–6 s on the crafted files) | 21 s |
| libstdc++ `std::sort` (g++-16 -O2) | **4 h 00 min 47 s** | 6.35 s |
| libc++ `std::sort` (clang++-23 -O2) | **8 h 26 min 57 s** | 6.40 s |
| Rust `sort_unstable` (rustc 1.100.1 -O, ipnsort) | **1 h 10 min 20 s** | 6.82 s |

Baseline data: 25,000,000 lines of three random lowercase letters (exactly 100,000,000 bytes). All three in-memory sorters beat GNU `sort` on random data — the pathology is input-specific.

## Reproducing

```
git clone https://github.com/tczajka/slow-sort && cd slow-sort
make data     # generate the adversarial .txt files into data/
make          # build bin/sort-libstdc++, bin/sort-libc++, bin/sort-rust
make time-libstdc++   # one sorter; `make time` runs all (many hours)
```

Minimal C++ reproducer (reads stdin, sorts, writes stdout):

```cpp
#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
int main() {
    std::ios::sync_with_stdio(false);
    std::vector<std::string> lines;
    for (std::string line; std::getline(std::cin, line);)
        lines.push_back(std::move(line));
    std::sort(lines.begin(), lines.end());
    for (const std::string& s : lines) std::cout << s << '\n';
}
```

Same idea in Rust with `lines.sort_unstable()` — stability is not needed for distinct strings.

## Why this happens

- **`std::sort` / `sort_unstable` are comparison sorts on a *user-supplied* comparator.** The usual introsort/pdqsort analysis assumes O(1) comparisons. Lexicographic string comparison is **not** O(1): cost is proportional to the shared prefix length. Crafted inputs (many strings sharing ever-longer common prefixes) turn the comparison count times comparison cost quadratic — a "bad input" attack on partition-based sorting, analogous to quicksort's classic quadratic pivoting case.
- **Why GNU `sort` is immune here:** it uses radix/binary MSB-first byte comparison plus external merge sort, so cost tracks *bytes read*, not pairwise prefix comparisons. No adversarial prefix structure matters.
- **libc++ being ~2x slower** than libstdc++ on its own adversarial file reflects different pivot/insertion-threshold choices in the introsort implementation — each library needs its own crafted input (note the per-library files: `slow-libstdc++-16.txt`, `slow-libc++-23.txt`, `slow-rust-1.100.txt`).

## Practical implications

1. **Benchmark sorting with adversarial-shaped data, not just random.** Real workloads (hostnames from a few domains, URLs under deep common paths, DNA reads, sorted-ish logs) have long shared prefixes.
2. **If prefix skew is expected, use a radix/MSD string sort** (or a two-key scheme: sort by length/crc first, then compare only within buckets).
3. **`std::stable_sort` / Rust `sort` are not the fix** — they trade the partitioning pathology for extra memory and different (still comparison-bound) prefix costs.
4. **Do not treat comparator cost as a constant** when reasoning about `O(n log n)` for strings; the honest bound is `O(n log n × L)` with `L` the average comparison cost, and `L` can grow to Θ(string length).

## References

- [tczajka/slow-sort on GitHub](https://github.com/tczajka/slow-sort) (MIT licensed)
- [libstdc++ `std::sort` documentation](https://en.cppreference.com/w/cpp/algorithm/sort)
- [Rust `sort_unstable` documentation](https://doc.rust-lang.org/std/primitive.slice.html#method.sort_unstable)

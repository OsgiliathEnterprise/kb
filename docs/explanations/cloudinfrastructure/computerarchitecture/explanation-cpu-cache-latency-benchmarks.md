---
title: CPU Cache Lines and Cache Levels Measured with C++ Benchmarks
diataxis: Explanation
domain: cloud-infrastructure
topic: computer-architecture
source: HackerNews / David Alvarez Rosa
source_url: https://david.alvarezrosa.com/posts/exploring-cpu-caches/
date: 2026-12-28
keywords:
- knowledge-base
- computer-architecture
- cloud-infrastructure
- explanations
---
# CPU Cache Lines and Cache Levels Measured with C++ Benchmarks

On an AMD Ryzen 7 PRO 8700GE (Zen 4), the article measures a memory hierarchy in which data access, rather than arithmetic, dominates latency. Each core has **32 KiB L1d** and **1 MiB L2**; eight cores share **16 MiB L3**. CPUs load data in **64-byte cache lines**.

## Cache-line benchmark

The stride benchmark multiplies every Kth element of a `uint32_t` array. Because each 64-byte line holds sixteen 32-bit integers, increasing K from 1 through 16 touches the same number of lines. Runtime therefore stays nearly flat instead of falling proportionally with the number of multiplications.

Reported timings include **38.4 ms at K=1**, **25.2 ms at K=32**, and **2.79 ms at K=1024**. Once the stride skips cache lines, memory-access cost falls sharply.

```cpp
auto BM_Step(benchmark::State& state) -> void {
  const auto K = state.range(0);
  auto array = std::vector<std::uint32_t>(64 * 1024 * 1024);
  for (auto _ : state) {
    for (auto i = std::size_t{0}; i < array.size(); i += K) {
      array[i] *= 3;
    }
    benchmark::ClobberMemory();
  }
}
```

## Cache-level benchmark

A second benchmark traverses a linked list and sorts its nodes so the next address is unpredictable; this reduces the prefetcher's ability to hide cache-level transitions. Measured node-access latencies were:

| Location | Latency |
| --- | ---: |
| L1d | 0.79 ns |
| L2 | 2.61 ns |
| L3 | 9.79 ns |
| DRAM | 107 ns |

The resulting staircase shows where the working set fits in each cache level. The practical optimization is therefore to improve data locality and access patterns, not merely to reduce instruction count. See `cpu-cache-hierarchy.excalidraw` for the measured hierarchy.

## References

- [Exploring CPU Caches](https://david.alvarezrosa.com/posts/exploring-cpu-caches/)
- [Reproducible C++ benchmark source](https://github.com/david-alvarez-rosa/CppPlayground/blob/main/dsa/cpu_caches.cpp)
- [Gallery of Processor Cache Effects](https://igoro.com/archive/gallery-of-processor-cache-effects/)

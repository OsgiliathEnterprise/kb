---
title: HNSW Construction in Go Improved with ILP, SIMD, and Batching
diataxis: Explanation
domain: AI-LLM
topic: vector-databases
source: DEV.to Tech News
source_url: https://dev.to/daria_smyr/how-i-sped-up-hnsw-index-construction-in-go-with-ilp-simd-and-batching-24o3
date: '2026-12-30'
keywords:
- knowledge-base
- vector-databases
- AI-LLM
- explanations
---
# HNSW Construction in Go Improved with ILP, SIMD, and Batching

The Emys project benchmarked HNSW compaction over 244,014 normalized 768-dimensional `float32` vectors. The largest gains came from changing the organization of distance calculations, not from adding a GPU.

![HNSW distance batching](hnsw-distance-batching.svg)

## Three optimizations

1. **Instruction-level parallelism:** split one dependent scalar sum into eight independent accumulators. Compaction fell from **5 min 53 s to 2 min 19 s**.
2. **ARM64 SIMD:** use NEON through `simd/archsimd` and fused multiply-add operations. A 768-dimensional dot-product microbenchmark fell from **286 ns to 217 ns**; full compaction fell from **2:19.264 to 2:01.336** (about 12% end to end, rather than the 24% microbenchmark reduction).
3. **Batch candidate distances:** compute distances to four candidate vectors in one pass over the shared target vector, then process results in the original order so the current cutoff is respected. With SIMD already enabled, build time fell from **121.389 s to 77.132 s (36.5%)** for the same 323,592,911 distance calculations. A separate microbenchmark measured about **290 ns** per distance with separate calls, **213 ns** for pairs, and **202 ns** for batches of four, all with zero allocations; the build-time gain also includes additional independent instruction chains, so it cannot be attributed solely to reusing the target vector.

On Go 1.27, architecture-specific SIMD APIs are experimental and require `GOEXPERIMENT=simd`; ARM64 support uses NEON. Go's official blog says experimental `amd64` SIMD support began in Go 1.26, while Go 1.27 adds `arm64` and `wasm`. The lower-level `simd/archsimd` API exposes fixed-width vector operations; scalable ARM64 SVE/SVE2 support was still future work. Without the experiment flag, Emys falls back to eight scalar accumulators on ARM64.

## Correctness checks

Changing accumulation order can change low-order bits and affect nearly tied graph decisions. The article tests dot products against sequential summation within tolerance, checks batched distances against individual calls, compares graph topology on fixed synthetic data, and requires Recall@10 of at least 99% against brute-force results in its query tests (at least 198 of 200 nearest-neighbor results).

These measurements are specific to the Emys implementation, Go version, vector dimensions, and Apple M5 Pro environment; they are not guaranteed speedups for other HNSW implementations.

## References

- [Original article and benchmarks](https://dev.to/daria_smyr/how-i-sped-up-hnsw-index-construction-in-go-with-ilp-simd-and-batching-24o3)
- [Go: Arch-specific SIMD in Go](https://go.dev/blog/archsimd)
- [Emys SIMD benchmark documentation](https://github.com/tryemys/emys/blob/74b39a7cf5b2d806a00123ab548de3046ea855cd/docs/simd.md)
- [Emys batching benchmark commit](https://github.com/tryemys/emys/commit/d2087a3613c78c7e60bc8c0a67c59cd021a55e7b)

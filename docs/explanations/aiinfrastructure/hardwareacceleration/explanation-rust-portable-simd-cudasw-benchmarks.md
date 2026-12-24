---
title: 'Ordinary Rust on Nvidia GPUs: portable SIMD and benchmark limits'
diataxis: Explanation
domain: ai-infrastructure
topic: hardware-acceleration
source: The New Stack
source_url: https://thenewstack.io/rust-beats-cuda-gpus/
date: '2026-12-24'
keywords:
- knowledge-base
- hardware-acceleration
- ai-infrastructure
- explanations
---
# Ordinary Rust on Nvidia GPUs: portable SIMD and benchmark limits

VectorWare reports that two changes to the CPU-oriented Rust `hyalite` library made it faster than the hand-tuned CUDASW++ 4.0 implementation on five Nvidia GPU models. The important engineering detail is that the changes use Rust's standard-library concurrency and SIMD abstractions rather than GPU-specific code.

## Two concrete changes

1. Replace CPU-specific SIMD paths with Rust's portable SIMD API (`std::simd`). The article notes that portable SIMD is still a trial/nightly feature.
2. Process multiple protein sequences concurrently so that more lanes in each 32-thread GPU warp remain occupied.

VectorWare says both changes use `std::thread` and `std::simd`, with no GPU-specific instructions and no `unsafe` blocks. That is a vendor claim about their implementation, not a guarantee that every Rust GPU port has the same properties.

## Reported measurements

| GPU | hyalite + VectorWare | CUDASW++ 4.0 | Reported gain |
| --- | ---: | ---: | ---: |
| GB10 / DGX Spark | 1,925 GCUPS | 1,629 GCUPS | 18% |
| H100 | 4,727 GCUPS | 4,073 GCUPS | 16% |
| B200 | 5,009 GCUPS | 4,325 GCUPS | 16% |
| L40S | 4,076 GCUPS | 3,850 GCUPS | 6% |
| A100 | 1,758 GCUPS | 1,694 GCUPS | 4% |

A related BLAKE3 example moved from CPU-specific SIMD to portable SIMD and then improved work distribution and memory access. Reported DGX Spark GPU throughput rose from 8.1 GB/s unmodified to 76.8 GB/s after portable SIMD and 103.3 GB/s after the additional changes; the CPU figure was 31.3 GB/s.

![Diagram 1 — explanation-rust-portable-simd-cudasw-benchmarks](explanation-rust-portable-simd-cudasw-benchmarks-excalidraw-1.svg)

## Limits on the claim

The 18% figure covers the core Smith-Waterman database-search operation, not a complete application. The article explicitly notes that VectorWare did not publish equivalent end-to-end measurements including CPU/GPU data-transfer overhead, and it had not yet published training or inference benchmarks. Treat the numbers as a reproducible lead for further benchmarking, not as evidence that ordinary Rust always beats tuned CUDA.

## References

- [The New Stack coverage and caveats](https://thenewstack.io/rust-beats-cuda-gpus/)
- [VectorWare's original benchmark report](https://www.vectorware.com/blog/beating-cuda-with-ordinary-rust/)

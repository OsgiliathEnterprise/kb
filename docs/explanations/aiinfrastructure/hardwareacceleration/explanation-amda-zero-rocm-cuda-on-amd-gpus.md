---
title: 'AMDA: Running Unmodified CUDA Binaries on AMD GPUs with a 10 MiB Pure-Rust,
  Zero-ROCm Runtime'
diataxis: Explanation
domain: ai-infrastructure
topic: hardware-acceleration
source: HackerNews
source_url: https://github.com/cleett/amda
date: 2026-12-16
keywords:
- knowledge-base
- hardware-acceleration
- ai-infrastructure
- explanations
---
# AMDA: Running Unmodified CUDA Binaries on AMD GPUs with a 10 MiB Pure-Rust, Zero-ROCm Runtime

**AMDA** (Show HN, Dec 2026) is a CUDA-compatible GPU computing stack written from scratch in `std`-only Rust — **zero ROCm, zero `nvcc`, zero external crates**. A `10.04 MiB` core runtime talks directly to the Linux kernel interfaces `/dev/kfd` and DRM render nodes, replacing AMD's `HIP → CLR → ROCr` userspace stack (typically 10–25 GB with LLVM) with drop-in shims for CUDA 12/13.5, cuBLAS/cuBLASLt, NCCL (`libnccl.so.2`) and NVML.

![AMDA stack vs stock ROCm stack](amda-cuda-on-amd-stack.svg)

## Why it matters

Running CUDA-compiled binaries on AMD hardware historically means either installing the full ROCm stack or using translation layers that still depend on ROCm/HIP (ZLUDA). AMDA removes the ROCm userspace dependency entirely by implementing its own hardware abstraction layer on top of kernel-mode KFD (Kernel Fusion Driver) interfaces:

| Runtime | Core footprint | ROCm dependency | Best fit |
| --- | --- | --- | --- |
| Stock ROCm | 10–25 GB | Native vendor stack | Daily serving, broad framework support |
| ZLUDA | Drop-in shim | Requires ROCm/HIP stack | Established CUDA-on-AMD compatibility |
| **AMDA** | **10.04 MiB core** | **None (`/dev/kfd` direct)** | Experimental CUDA binaries without ROCm |

It targets **CDNA** (`gfx908`/`90a`/`942` MI300X & MI325X/`950`) and **RDNA2/3/3.5/4** (`gfx1030`, `gfx1100`–`1103`, `gfx1150`/`1151` Strix Halo, `gfx1200`/`1201`) with **no GPU allowlists**.

## Architecture: the crate graph

Five-layer stack (see `docs/ARCHITECTURE.md`), all pure Rust:

- **`amda-cuda` / `amda-cublas` / `amda-nccl` / `amda-nvml`** — drop-in C ABI shims. They export the *NVIDIA* symbol names (`cuGetProcAddress_v2`, `cublasGemmEx`, `ncclAllReduce`, `nvmlDeviceGetMemoryInfo`, …) with GNU `.symver` versioning (`@@libcudart.so.12`, `@@libnccl.so.2`), so an unmodified CUDA binary loads them as if they were NVIDIA's libraries.
- **`amda-runtime`** — slab VRAM allocator, VMM registry, stream capture + CUDA Graph exec updates, hazard-verified wavefront scheduler with AQL barrier elision, on-demand single-kernel JIT for multi-template PTX fatbins, live Tier 0 → Tier 1 code-object hot-swap, and a dual-backend differential oracle (`diff --lhs gfx1100 --rhs gfx942`) for correctness testing.
- **`amda-compiler`** — fatbin unpacker (LZ4/DEFLATE/Zstd), a PTX lexer/parser (`sm_61`–`sm_90`, PTX `8.5`–`9.x`, incl. `mma.sync`, `dp4a`, `shfl.sync`, `vote.sync`), INT8-MFMA `MMQ` kernels, CDNA3 GEMM/FP8 microkernels, cross-kernel IR fusion (e.g. in-graph fused tensor-parallel `GEMV + AllReduce + ResidualAdd + RMSNorm`), and a **Tier 0 pure-Rust native AMDGPU ISA JIT** (~54–220 µs cold compile, claimed 100×–468× faster than LLVM), with an optional Tier 1 LLVM IR emitter in a separate sidecar tarball.
- **`amda-hal`** — the kernel-facing layer: opens `/dev/kfd` + `/dev/dri/renderD*` ioctls directly, allocates `2 MiB` PDE-isolated **64-byte HSA AQL queues** (`ptrs_alloc`), shared per-device scratch via `AMDKFD_IOC_SET_SCRATCH_BACKING_VA`, SDMA DMA copy rings (`KFD_IOC_QUEUE_TYPE_SDMA`), interrupt-driven sync via `AMDKFD_IOC_WAIT_EVENTS`, coherent multi-GPU peer VRAM mapping over xGMI/PCIe, plus a deterministic `MockBackend` virtual AMD GPU (Wave32 & Wave64) for CI.
- **`amda-elf`** — AMDGPU HSACO ELF64 parser/builder with the 64-byte `AmdhsaKernelDescriptor` and MessagePack `PT_NOTE` codec.

**Two-layer execution model:** 42 embedded LZ4-compressed AOT HSACOs (~4.3 MiB) cover six hot SKUs; unseen PTX kernels hit the Tier 0 Rust JIT with a SHA-256 HSACO artifact cache. A `amda cc` / `scripts/amda-nvcc` wrapper (Clang 18–22) compiles `.cu` sources to PTX-free AMDGPU ELF64 or hybrid fatbins.

## Reported benchmarks (same-GPU, unmodified CUDA binary)

| Workload | GPU | AMDA | Stock ROCm (HIP 7.17) | Ratio |
| --- | --- | ---: | ---: | ---: |
| Qwen2.5-0.5B Q4_0 decode (tg128) | MI300X | 1,007.3 tok/s | 788.3 tok/s | **1.28×** |
| Qwen2.5-7B Q4_0 pp512 | MI300X | 14,970 tok/s | 12,586 tok/s | 1.19× |
| 4096³ BF16 GEMM | MI325X | 834.1 TF/s | 828.8 TF/s | 1.01× |
| 4096³ FP8 GEMM | MI325X | 1,488.5 TF/s | 1,499.1 TF/s | 0.99× |
| GQA FlashAttention-2 (28Q/4KV, S=2048) | MI325X | 264.9 TF/s | — | 0 accuracy failures |

## Practical caveats (early-stage project)

1. **Maturity** — ~39 commits / 107 stars at Show HN capture; kernel-driver edge cases are likely. Keep stock ROCm or Vulkan `llama.cpp` for daily serving; isolate AMDA with `LD_LIBRARY_PATH` pointing at its shims for experiments.
2. **PTX window** — parsing is scoped to `sm_61`–`sm_90` / PTX `8.5`–`9.x`; binaries built *only* for newer targets fail.
3. **Benchmarks are datacenter-only** — published speedups cover MI300X/MI325X; consumer RDNA performance is unverified.
4. **Open-core split** — core crates are Apache-2.0; LLVM sidecar and enterprise features are separated per `docs/OPEN_CORE.md`, with a clean-room contribution policy.
5. **Benchmarks are self-reported, not independently reproduced** — third-party coverage (AI Weekly, theterminal.space) found no external reproduction; the headline 1.28× sits on a 0.5 B model where launch overhead dominates, and RDNA results were produced with LLVM + the `MockBackend` rather than real silicon. No cuDNN/cuFFT/cuSPARSE or SASS translation.
6. **CUDA EULA exposure** — NVIDIA's EULA has barred translation layers targeting non-NVIDIA hardware since mid-2021; the project README does not address this legal surface (flagged by independent coverage, unresolved as of capture).

## Quickstart

```bash
RUSTFLAGS="-D warnings" cargo test --workspace
cargo run -p amda-cli -- doctor                       # hardware probe
AMDA_MOCK_DEVICES=8 AMDA_MOCK_ARCH=gfx942 \
  cargo run -p amda-cli -- doctor                     # virtual 8-GPU node
cargo run -p amda-cli -- cc kernel.cu -o /tmp/k && /tmp/k
cargo run -p amda-cli -- diff --lhs gfx1100 --rhs gfx942   # differential oracle
./scripts/install_dropin_shims.sh target/debug dist/lib     # libcuda.so.1 etc.
```

`AMDA_TRACE=1` enables the structured tracer; `amda-cli profile --json` emits traces.

## References

- [AMDA repository (cleett/amda)](https://github.com/cleett/amda)
- [AMDA ARCHITECTURE.md — 5-layer stack, tiered JIT](https://github.com/cleett/amda/blob/main/docs/ARCHITECTURE.md)
- [AMDA COMPARISON.md — vs ROCm/HIP, ZLUDA, SCALE, BarraCUDA](https://github.com/cleett/amda/blob/main/docs/COMPARISON.md)
- [AMDA OPEN_CORE.md — license boundary and /dev/kfd HAL scope](https://github.com/cleett/amda/blob/main/docs/OPEN_CORE.md)
- [VRAM Lab: AMDA runs CUDA on AMD in 10 MiB without ROCm — here is the catch](https://vramlab.dev/en/amda-cuda-amd-gpus-without-rocm)
- [AI Weekly alert — independent coverage flagging unreproduced benchmarks and CUDA EULA](https://aiweekly.co/alerts/amda-10-mb-rust-runtime-runs-cuda-binaries-on-amd-gpus)

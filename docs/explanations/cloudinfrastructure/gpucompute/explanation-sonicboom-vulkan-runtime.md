---
title: 'SonicBoom v0.2.0: Vulkan backend scope and evidence boundaries'
diataxis: Explanation
domain: cloud-infrastructure
topic: gpu-compute
source: HackerNews
source_url: https://hardenedvault.com/articles/sonicboom-v0-2-0
date: '2026-12-26'
keywords:
- knowledge-base
- gpu-compute
- cloud-infrastructure
- explanations
---
# SonicBoom v0.2.0: Vulkan backend scope and evidence boundaries

The RSS article announces SonicBoom v0.2.0 with a Vulkan 1.2+ compute backend, portable embedded SPIR-V shaders, unified-memory zero-copy paths, and a single shared-library deployment model. The repository confirms the version and exposes the backend as a CMake option, but the article's performance numbers are project-reported claims rather than independent measurements.

## Verified build and architecture facts

The public `CMakeLists.txt` for v0.2.0 shows:

- Project version `0.2.0`.
- `SONICBOOM_USE_VULKAN` is **OFF by default** and enables a Vulkan 1.2+ backend for the dense LLM path.
- CPU support is always enabled; CUDA is opt-in with `SONICBOOM_USE_CUDA=ON`.
- MLIR is required for the Boom IR compiler path. A build must provide a usable MLIR/LLVM installation through `MLIR_INSTALL_PREFIX`, `MLIR_DIR`, or `LLVM_DIR`.
- The public API includes a stable C ABI and Guile bindings; the README describes a native runtime with no Python interpreter in inference.

Relevant configuration options are therefore:

```cmake
-DSONICBOOM_USE_VULKAN=ON
-DSONICBOOM_USE_CUDA=OFF
```

Enabling Vulkan does not make the rest of the build self-contained: MLIR, image codecs, and the other dependencies declared by CMake still need to be installed or supplied.

## Scope and claims to treat carefully

The article says Vulkan currently covers dense LLM inference and selected MoE/Gated DeltaNet models, while the remaining modalities and QLoRA training remain CUDA-first. It also describes a Libre SBOM as work in progress, not a finished artifact. The release announcement reports a **14.5 MiB Vulkan-only shared library** (6.1 MiB portable tarball) and a **94 MiB full CUDA library**, down from 131 MiB; these are project-reported release metrics, not independent measurements.

Its benchmark table reports, for example, 35.2 tokens/s for Qwen2.5-7B Q4_K_M on an RTX 3050 and 1,094/1,094 passing Vulkan operation tests on NVIDIA and Intel Arc. Those figures should be reproduced with the repository's benchmark scripts before being used in a production decision. The README's quick start still shows a CUDA-specific build and model download, so the Vulkan path should be validated on the target hardware rather than assumed from the announcement.

![Diagram 1 — explanation-sonicboom-vulkan-runtime](explanation-sonicboom-vulkan-runtime-excalidraw-1.svg)

## References

- [HardenedVault: SonicBoom v0.2.0 announcement — original RSS article](https://hardenedvault.com/articles/sonicboom-v0-2-0)
- [SonicBoom source repository](https://github.com/hardenedlinux/SonicBoom)
- [SonicBoom CMakeLists.txt — backend options and dependencies](https://github.com/hardenedlinux/SonicBoom/blob/master/CMakeLists.txt)
- [SonicBoom releases](https://github.com/hardenedlinux/SonicBoom/releases)

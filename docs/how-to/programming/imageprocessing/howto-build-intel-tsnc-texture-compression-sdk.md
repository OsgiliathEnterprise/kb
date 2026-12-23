---
title: Build and Evaluate the Intel TSNC Texture Compression SDK on Windows 11
diataxis: How-to Guide
domain: programming
topic: image-processing
source: DEV.to Tech News
source_url: https://dev.to/mango7777/intel-open-sources-tsnc-neural-texture-compression-sdk-claiming-18x-smaller-textures-526e
date: 2026-12-22
keywords:
- knowledge-base
- image-processing
- programming
- how-to
---
# Build and Evaluate the Intel TSNC Texture Compression SDK on Windows 11

Intel's **Texture Set Neural Compression (TSNC) SDK** is a public, MIT-licensed SDK for compressing multi-channel PBR material sets. It provides C/C++ compression and decompression APIs, an HLSL shader API, command-line tools, and a TSNC Editor. The design trades storage and VRAM footprint for GPU decompression work; it is not a drop-in replacement for fixed-function BCn texture formats.

Phoronix independently reports Intel's **up to 18×** claim against uncompressed textures and says Intel Arc B-Series is the main focus, with A-Series and AMD/NVIDIA GPUs also supported. Do not confuse this SDK with the older `GameTechDev/TextureSetNeuralCompressionSample` repository: that project is archived, uses DirectX 12 Cooperative Vectors, and has different prerequisites and build instructions.

![TSNC compression and runtime decode pipeline](tsnc-compression-pipeline.svg)

## 1. Check the build prerequisites

The official repository currently documents a Windows-first build:

- Visual Studio 2022 with **Desktop Development for C++**.
- Windows 11 SDK **10.0.22621.0** for Desktop C++ x86/x64.
- **CMake 4.0 or newer**.
- Current GPU drivers with **Shader Model 6.10** support.

The article describes Direct3D 12 as the initial runtime target. Do not assume that the repository is ready for Linux, Vulkan, or older GPU architectures without checking the current documentation.

## 2. Clone, configure, and build

```bash
git clone https://github.com/intel/tsnc
cd ./tsnc
git submodule update --init --recursive
cmake -B _build
cmake --build _build --config Release --parallel
```

Run the unit tests from the build directory:

```bash
cd ./_build
ctest -C Release -L Unit
```

The repository also contains `docs/`, `examples/`, `tools/`, and `tests/`; consult the included documentation for the exact `encode`, `decode`, and `dump` tool usage rather than inferring command-line arguments.

## 3. Evaluate the compression claim correctly

Intel's **up to 18×** figure is a best-case comparison against raw, uncompressed texture data. The source article reports roughly **3.8×** savings against ordinary BC7/BC5/BC1 material sets, depending on content and preset; treat that as a report of another measurement, not a universal guarantee.

Before adopting TSNC in a production pipeline, measure:

1. **Offline encoding time** for representative 4K material sets and build-farm capacity.
2. **Disk, streaming, and VRAM savings** against the formats your engine already uses.
3. **Shader/ALU or matrix cost** on every target GPU, including fallback paths.
4. **Visual quality**, mipmapping, virtual-texturing alignment, and streaming behavior during camera cuts.

The official README lists a known issue that can produce lower texture-set quality when training on AMD GPU hardware. Record that limitation in the evaluation plan.

## References

- [Original DEV.to article](https://dev.to/mango7777/intel-open-sources-tsnc-neural-texture-compression-sdk-claiming-18x-smaller-textures-526e)
- [Intel TSNC SDK repository and build instructions](https://github.com/intel/tsnc)
- [Phoronix: Intel announces open-source TSNC](https://www.phoronix.com/news/Intel-Texture-Set-Neural-TSNC)
- [Archived predecessor sample](https://github.com/GameTechDev/TextureSetNeuralCompressionSample) — different Cooperative Vectors demo; do not use its build instructions for `intel/tsnc`.

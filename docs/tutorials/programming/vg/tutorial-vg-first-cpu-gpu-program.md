---
title: 'VG: Run a First CPU/GPU Parallel Program'
diataxis: Tutorial
domain: programming
topic: vg
source: HackerNews
source_url: https://github.com/Kaiyao-Ge/vg-api
date: '2026-12-30'
keywords:
- knowledge-base
- vg
- programming
- tutorials
---
# VG: Run a First CPU/GPU Parallel Program

VG is an experimental language for heterogeneous parallel programming on CPUs and GPUs. A `cpu` function coordinates work while `gpu` functions iterate over array elements, grid cells, or fragments with `parallel for` syntax. The compiler derives an execution plan from function reads and writes; the runtime manages storage, transfers, and synchronization.

![VG CPU/GPU execution and synchronization](vg-cpu-gpu-execution.svg)

## 1. Choose a target and install

The project offers v0.3.0 downloads for Windows and Linux x86-64. Apple silicon users on macOS 26 or later can use the developer-preview build instructions. The Vulkan target requires a Vulkan 1.3 device; the `native` target is compute-only on the CPU.

Pin the release or source revision before following examples. VG explicitly warns that its syntax and rules may change.

## 2. Create a small shared-array program

Save this as `twice.vg`:

```vg
gpu void twice(Array<int>& a) {
    parallel for (int i : range(a.length())) a[i] *= 2;
}

cpu void main() {
    Array<int> a(100);
    a[42] = 42;
    twice(&a);
    print(a[42]);
}
```

The `&a` argument allows the GPU function to modify the array. On Vulkan, `twice` may return while the GPU is still working; the CPU read of `a[42]` waits if necessary. VG handles the transfer and barrier.

## 3. Run on CPU or Vulkan

From a Windows `vg` directory:

```powershell
.\vg run twice.vg --target native
.\vg run twice.vg
```

On Linux and macOS, replace `.\vg` with `./vg`. Both variants are expected to print `84`; omitting `--target native` selects the Vulkan device.

## 4. Inspect the execution plan

VG can check entry points without running them and emit compiler decisions as JSON:

```powershell
.\vg check examples/simulation/thermal
.\vg check examples/compute/pressure.vg --plan
```

In the pressure-solver plan, look for `overwrite`: when every cell is written and old values are unnecessary, the compiler can avoid copying them first.

## Limits to check before adoption

- No debugger or package manager is available yet.
- The native target's `gpu` functions cannot use vectors or matrices.
- The Vulkan target supports compute and raster graphics; drawing requires Vulkan even for offscreen work.
- The published GPT-2 training figures are one local run, not a portable benchmark guarantee.

The commands and source above come from the project documentation; they were not executed during this KB run.

## References

- [VG repository and quick start](https://github.com/Kaiyao-Ge/vg-api)
- [VG documentation: get started](https://kaiyao-ge.github.io/vg-api/)
- [VG CLI and execution-plan documentation](https://kaiyao-ge.github.io/vg-api/cli/)
- [VG v0.3.0 release](https://github.com/Kaiyao-Ge/vg-api/releases/tag/v0.3.0)

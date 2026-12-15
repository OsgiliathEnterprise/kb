---
title: 72-Hour GPU Server Burn-In and Acceptance Checklist Before Production
diataxis: How-to Guide
domain: ai-infrastructure
topic: gpu-cluster-operations
source: DEV.to Tech News
source_url: https://dev.to/sun_xinying_465a9972f0284/dont-rack-that-gpu-server-yet-our-72-hour-burn-in-checklist-before-production-2fph
date: 2026-12-15
keywords:
- knowledge-base
- gpu-cluster-operations
- ai-infrastructure
- how-to
---
# 72-Hour GPU Server Burn-In and Acceptance Checklist Before Production

New 8-GPU AI servers rarely arrive dead — they arrive *subtly wrong*: one GPU throttling under sustained thermal load, an NVLink bridge dropping packets only at peak bandwidth, an InfiniBand transceiver throwing silent ECC errors. Undetected, these masquerade three weeks later as "flaky PyTorch jobs". This is a phased acceptance checklist (from an APAC AIDC operations team) to run in a controlled 72-hour staging window **before** signing the delivery form — pulling a node out of a live Kubernetes/Slurm cluster for RMA diagnostics costs far more than three days of staging.

## Phase 1 — Physical, power, thermal baseline (hours 0–4)

Before running a single CUDA kernel:

- **BOM & firmware parity**: chassis matches the Bill of Materials; BIOS, BMC, and GPU VBIOS versions are **identical across every node** — mixed firmware across identical servers is a classic root cause of inconsistent PCIe link speeds.
- **Power**: test N+1 PSU failover *under load*; verify rack PDU phase balance before spinning all 8 GPUs up simultaneously.
- **Thermals**: cold-aisle inlet temperatures within vendor spec; fan curves ramp properly when the BMC reports elevated hotspot deltas.

## Phase 2 — GPU compute and memory stress (hours 4–36)

`nvidia-smi` only proves the driver sees the card. It won't catch marginal HBM cells or thermal-paste defects that surface after six hours at 700 W TDP. Run continuous matmul + memory-stress loops — DCGM level-3 diagnostics alongside sustained `gpu-burn` — while logging telemetry every 10 seconds:

```bash
# NVIDIA Data Center GPU Manager level-3 diagnostic (JSON for the acceptance record)
sudo dcgmi diag -r 3 -j > /var/log/acceptance/dcgmi_level3.json

# Clocks, power draw, thermal throttling, ECC errors in real time
nvidia-smi dmon -s pucvmet -d 10 -o DT > /var/log/acceptance/gpu_telemetry.log
```

**Fail the node on:**

- any **uncorrectable double-bit ECC error (DBE)** or rising rows of remapped HBM memory;
- **SW Thermal Slowdown** or **HW Power Brake** events while ambient inlet temps are normal (points at a paste/cooling defect, not the room);
- **clock-speed variance > 5%** across identical GPUs in the same chassis.

## Phase 3 — Interconnect and fabric validation (hours 36–60)

Multi-GPU training is only as fast as the slowest link; one degraded NVLink lane or dirty optical transceiver bottlenecks an entire AllReduce collective across dozens of nodes.

- **Intra-node**: `nccl-tests` `all_reduce_perf` across all GPUs in the box; bus bandwidth must hit the expected theoretical threshold for the NVLink generation.

```bash
# Single-node 8-GPU NCCL AllReduce bandwidth verification
./build/all_reduce_perf -b 8M -e 8G -f 2 -g 8
```

- **Inter-node (InfiniBand / RoCEv2)**: verify physical link width and speed (`ibstat`, `ethtool`); check optical transceiver **DOM Rx/Tx power levels** (dirty/degraded optics fail here, not in short tests); run multi-node NCCL to catch packet drops or PFC (Priority Flow Control) pauses under saturation.

## Phase 4 — Storage I/O and out-of-band recovery (hours 60–72)

- **Sustained NVMe writes**: `fio` sequential + random write profiles for **at least 2 hours** — enterprise drives can look fine until SLC caches fill, then hit thermal throttling or write-amplification cliffs exactly when checkpoint writes hammer the scratch array.
- **Cold reboot / OOB recovery**: hard power cycle via IPMI or Redfish; the node must boot cleanly with no manual console intervention, and all PCIe devices plus fabric interfaces must re-enumerate cleanly.

## Operational takeaway

Treat acceptance as an **automated, repeatable pipeline** (fixed log paths, JSON artifacts, pass/fail thresholds) rather than a manual inspection round — it turns hardware delivery from a gamble into a predictable baseline. The smoothest deployments start even earlier: align power density, thermal headroom, and warranty SLAs during procurement, before the purchase order is signed.

## References

- Original article: [Don't Rack That GPU Server Yet: Our 72-Hour Burn-In Checklist Before Production — DEV.to](https://dev.to/sun_xinying_465a9972f0284/dont-rack-that-gpu-server-yet-our-72-hour-burn-in-checklist-before-production-2fph)
- Tooling: [NVIDIA DCGM diagnostics reference](https://docs.nvidia.com/datacenter/dcgm/latest/dcgm-api/dcgm-api-diag-modules.html), [nccl-tests](https://github.com/NVIDIA/nccl-tests), [gpu-burn](https://github.com/wilicc/gpu-burn), [fio](https://github.com/axboe/fio)
- Related: [[explanation-openai-jalapeno-chip-first-benchmarks]] (ai-infrastructure)

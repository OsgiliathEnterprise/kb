---
title: Prevent SGLang HiCache Host OOM with Ratio and Size Caps
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: DEV.to Tech News
source_url: https://dev.to/flashkvhq/3-of-5-default-llm-kv-cache-presets-oom-a-512-gib-host-when-sglang-hicache-ratio-stays-unclamped-44mj
date: '2026-12-29'
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# Prevent SGLang HiCache Host OOM with Ratio and Size Caps

## Source finding

The source reports an SGLang worker killed by the Linux OOM killer after hierarchical caching was enabled with an unclamped `--hicache-ratio`. On a 512 GiB host, reserving 20% for Linux page cache and runtime buffers leaves a source-calculated usable host KV budget of 409.6 GiB. These measurements and preset calculations are source-reported, not independently reproduced here.

![SGLang HiCache memory budget](sglang-hicache-oom-budget.svg)

## Memory budget model

For each model and precision, calculate KV memory per session and then scale it by concurrency. The source verifier uses binary GiB (1,048,576 KiB):

```python
kv_kib = models_fp8_kib[model_id] * precision_factor[precision]
gib_per_session = (kv_kib * ctx_k * 1024.0) / 1048576.0
total_kv_gib = gib_per_session * concurrency

dram_gib = total_kv_gib * dram_fraction
usable_host_gib = host_dram_gib * 0.8
host_oom_risk = dram_gib > usable_host_gib

import math

dram_per_session = gib_per_session * dram_fraction
max_safe_concurrency = (
    math.floor(usable_host_gib / dram_per_session)
    if dram_per_session > 0
    else 0
)
```

Validate inputs before running the calculation; reject non-finite values and guard against a non-positive DRAM-per-session value.

## Worked example: `ds-cluster`

For DeepSeek-V3.2 MLA in FP8, the source uses 70 KiB/token, a 128K context, 256 concurrent sessions, and the `balanced` 10% HBM / 20% DRAM / 70% NVMe split:

```text
gib_per_session = 70 * 128 * 1024 / 1048576 = 8.75 GiB
total_kv_gib   = 8.75 * 256 = 2240 GiB
dram_gib       = 2240 * 0.20 = 448 GiB
usable_host    = 512 * 0.80 = 409.6 GiB
shortfall      = 448 - 409.6 = 38.4 GiB
max safe concurrency = floor(409.6 / (8.75 * 0.20)) = 234
```

The source-derived launch-flag values for this example are:

```text
--enable-hierarchical-cache --hicache-ratio 1.83 --hicache-size 410
```

Verify flag support and semantics against the installed SGLang version before deployment.

## Source preset calculations

| Preset | Split / hit rate | Context x concurrency | Total KV (GiB) | DRAM slice (GiB) | 512 GiB host OOM gap | Source clamped ratio / size | Max safe concurrency |
|---|---|---:|---:|---:|---:|---:|---:|
| `m4-agent` | balanced / 80% | 1000K x 128 | 4000.0 | 800.0 | +390.4 GiB | 1.02 / 410 GiB | 65 |
| `ds-cluster` | balanced / 75% | 128K x 256 | 2240.0 | 448.0 | +38.4 GiB | 1.83 / 410 GiB | 234 |
| `qwen-rag` | maxsave / 85% | 128K x 128 | 1504.0 | 225.6 | 0.0 GiB | 3.00 / 226 GiB | 232 |
| `scout-512k` | balanced / 80% | 512K x 64 | 3072.0 | 614.4 | +204.8 GiB | 1.33 / 410 GiB | 42 |
| `small-api` | lowlat / 70% | 32K x 12 | 96.0 | 33.6 | 0.0 GiB | 2.33 / 34 GiB | 146 |

## Deployment procedure

1. **Set a host-RAM budget.** Reserve capacity for the OS and runtime rather than treating all physical RAM as available for KV.
2. **Calculate total KV and the DRAM slice.** Use the model's actual KV footprint, precision, context length, concurrency, and tier split.
3. **Compare the DRAM slice with usable host RAM.** If it exceeds the budget, do not approve the launch unchanged.
4. **Clamp or reduce.** Cap concurrency at the calculated safe value, pass both ratio and size caps where supported, reduce context/concurrency, spill more prefixes to NVMe, or increase host RAM.
5. **Add a pre-deploy verifier.** Reject invalid, non-finite, or boolean inputs; test boundary cases and concurrency inversion. Treat a verifier failure as a deployment failure.
6. **Watch for the ratio-floor trap.** On small hosts, SGLang's minimum ratio can still request more host memory than is available unless an explicit size cap is set.

## References

- [DEV.to source article: SGLang HiCache presets and OOM calculations](https://dev.to/flashkvhq/3-of-5-default-llm-kv-cache-presets-oom-a-512-gib-host-when-sglang-hicache-ratio-stays-unclamped-44mj)
- [FlashKV tiered KV-cache sizing calculator linked by the source](https://flashkv.com/)

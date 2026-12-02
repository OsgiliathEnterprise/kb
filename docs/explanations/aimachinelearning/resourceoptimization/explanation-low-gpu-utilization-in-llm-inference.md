---
title: Why GPUs Run at ~40% During LLM Inference and How Serving Engines Fix It
diataxis: Explanation
domain: ai-machine-learning
topic: resource-optimization
source: DZone AI/ML
source_url: https://dzone.com/articles/fix-gpus-running-40-percent
date: 2026-12-02
keywords:
- knowledge-base
- resource-optimization
- ai-machine-learning
- explanations
---
# Why GPUs Run at ~40% During LLM Inference and How Serving Engines Fix It

Deploy an open-weights model like Llama 3 on your own hardware and `nvidia-smi` often shows the confusing state: **VRAM nearly full (93.7%) while GPU-Util hovers between 35% and 45%**. The hardware is not waiting on math — it is waiting on memory, spending most clock cycles moving weights and cached tokens across the bus while compute cores sit idle.

## Prefill vs decode: two very different phases

Every generative request runs in two phases with opposite bottlenecks:

1. **Prefill** (prompt processing): the whole prompt goes through one forward pass as large matrix multiplications — Tensor Cores fully saturated, **compute-bound**.
2. **Decode** (token generation): one token at a time; each step must read *every* model parameter plus all historical context from VRAM into on-chip SRAM. Arithmetic intensity is minimal — **memory-bandwidth-bound**.

Generation needs hundreds of sequential decode steps while prefill takes one, so the overwhelming majority of execution time is spent in the memory-bound phase. That is why "GPU-Util" (fraction of time *any* kernel was active) is deceptive: a memory-bound loop copying bytes can register high utilization while doing negligible math.

## The batching economy: amortizing weight transfers

For a 70B model in 16-bit precision, generating one token means moving roughly **140 GB of weights** across the memory bus. With batch size 1 that happens per token; with batch size 32 the same weights are read once and reused for all 32 streams in the same forward pass. Scaling from batch 1 to 32 is sub-linear (attention and KV cache scale with batch), but amortizing the static weight read typically yields about an order of magnitude more aggregate throughput (roofline analysis, Pope et al., MLSys '23).

So the entire game is: **keep the batch as large as possible**. Two structural problems historically prevented that.

### Static batching and the straggler problem

Request lengths are unpredictable (2 tokens vs 850 in the same batch). Under static batching, a finished request cannot leave its slot in the fixed-dimension tensor — for the remaining iterations the GPU does matrix ops on padded zeros until the slowest sequence ends.

### The KV cache footprint and contiguous allocation

To avoid recomputing attention, transformers store Key/Value tensors per token:

```
bytes_per_token = 2 (K and V) × layers × kv_heads × head_dim × bytes_per_value
```

Llama 3 70B in fp16 (80 layers, 8 KV heads via GQA, head dim 128): `2 × 80 × 8 × 128 × 2 = 327,680 bytes ≈ 320 KB per token`. An 8,192-token conversation needs **2.56 GB** of KV cache alone; 40 concurrent requests at that length exceed 100 GB on top of weights.

CUDA allocators require contiguous buffers, and engines cannot predict output length, so naive frameworks pre-allocated for the *maximum* possible sequence. Kwon et al. (SOSP '23) measured that in production systems **only 20.4%–38.2% of reserved KV cache memory stored actual token states** — the rest lost to over-reservation, internal fragmentation, and external fragmentation. Memory exhausted by empty reservations forced tiny batch sizes; the cores starved.

## PagedAttention: borrowing virtual memory from the OS

PagedAttention breaks each sequence's KV cache into fixed-size physical blocks (pages of 16 or 32 tokens). A central **block table** maps logical indices to non-contiguous physical blocks in VRAM:

- Blocks are allocated on demand — only for the prompt at first, one more block when the active one fills.
- Worst-case waste per sequence is bounded by the unfilled slots of its final block (≤15 tokens with 16-token pages) → near-zero fragmentation as context grows.
- **Prefix sharing / copy-on-write**: multiple logical block tables can point at the same read-only physical blocks, so a shared system prompt is evaluated once and referenced by all sessions; unique appends get private blocks on write.

With the freed VRAM, far more concurrent sequences fit — which enables:

## Continuous batching (iteration-level scheduling)

Proposed in Orca (Yu et al., OSDI '22), which reported up to **36.9× throughput** over FasterTransformer at matched latency on a 175B model. The engine reschedules after *every token step*: all active sequences run one forward pass; a sequence that emits EOS is evicted immediately, its blocks freed to the pool, and a queued request admitted for the next step. The batch stays saturated; fast requests never hold others hostage.

The SOSP '23 evaluation (A100-80GB × 1/4/8, OPT-13B/66B/175B, LLaMA-13B, ShareGPT and Alpaca traces) shows vLLM's gains over FasterTransformer and Orca variants come directly from this: less memory waste → denser packing → higher throughput.

## Two failure modes to know

- **Prefill bubble**: a huge incoming prompt (e.g., a 6,000-token RAG document) monopolizes the GPU for 200 ms+, pausing every active decode stream and causing visible stutter. Fix: **chunked prefill** (Sarathi-Serve, Agrawal et al. 2024) splits large prompts into ~512-token chunks co-scheduled with decodes; enabled by default in recent vLLM (v0.6+) — verify in the server startup log.
- **Preemption under memory exhaustion**: because vLLM overcommits (no per-request pre-allocation), a full block pool triggers preemption — an active sequence's KV blocks are swapped to host RAM or dropped and recomputed from the prompt later. In monitoring this appears as sudden, severe tail-latency spikes.

## Production diagnostic checklist (vLLM Prometheus `/metrics`)

| Observation | Root cause | Remedy |
| --- | --- | --- |
| `num_requests_waiting > 0` while `gpu_cache_usage_perc < 0.60` | Requests queueing although memory is free | `--max-num-seqs` ceiling too low — raise it |
| `gpu_cache_usage_perc ≈ 1.0` and `num_preemptions_total > 0` | KV pool exhausted; active requests aborted/recomputed | Lower concurrency, reduce `--max-model-len`, or add tensor-parallel capacity |
| Steady mean ITL but periodic p99 spikes | Long prompts stalling active decodes | Confirm chunked prefill is active in startup logs |

## Ecosystem

These techniques are now standard: **SGLang** adds RadixAttention (explicit radix tree for automatic KV reuse across multi-turn/structured decoding); **TensorRT-LLM** ships native in-flight batching with paged memory fused into custom Tensor Core kernels; **Hugging Face TGI** uses continuous batching with FlashAttention/paged kernels tuned for Kubernetes.

Bottom line: if a serving pipeline still runs unbatched or on static batching, moving to a paged-memory engine with iteration-level scheduling is the most reliable way to raise GPU utilization and cut cost per token.

## Diagram

![prefill/decode phases and PagedAttention block table](diagram-prefill-decode-pagedattention.svg)

## References

- [How to Fix Low GPU Utilization in LLMs (DZone, 2026-12-01)](https://dzone.com/articles/fix-gpus-running-40-percent)
- Kwon et al., *Efficient Memory Management for Large Language Model Serving with PagedAttention*, SOSP '23
- Yu et al., *Orca: A distributed serving system for Transformer-based generative models*, OSDI '22
- Agrawal et al., *Taming throughput-latency tradeoff in LLM inference with Sarathi-Serve*, arXiv:2403.02310
- Pope et al., *Efficiently Scaling Language Model Inference*, MLSys '23

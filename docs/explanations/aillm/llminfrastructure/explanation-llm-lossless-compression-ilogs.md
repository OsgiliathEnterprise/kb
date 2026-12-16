---
title: 'ilogs: How Voyage AI Made LLM-Based Lossless Compression Practical for Agent
  Logs'
diataxis: Explanation
domain: AI-LLM
topic: LLM-Infrastructure
source: HackerNews
source_url: https://blog.voyageai.com/2026/12/15/way-faster-lossless-compression-with-llms/
date: 2026-12-16
keywords:
- knowledge-base
- LLM-Infrastructure
- AI-LLM
- explanations
---
# ilogs: How Voyage AI Made LLM-Based Lossless Compression Practical for Agent Logs

Voyage AI released **ilogs**, an LM-based lossless text compressor that beats the strongest classical baseline (paq8px -8) by **1.4x on ratio at ~26x the speed** on agent logs + Wikipedia. The motivating problem: coding-agent logs are exploding in size — the logs OpenAI reported in the HuggingFace incident were ~10,000x the size of all Wikipedia text — and security auditing requires *keeping* them, so storage cost is the bottleneck. See diagram: [ilogs-compression-pipeline.excalidraw](ilogs-compression-pipeline.svg)

## Why LLM compression was impractical before

The core idea (Shannon 1948 → arithmetic coding, Delétang et al. 2023): a model's next-token probabilities define near-optimal codes — an [arithmetic coder](https://en.wikipedia.org/wiki/Arithmetic_coding) spends ~-log2(p) bits per token, so text the LM predicts well costs almost nothing. Prior neural compressors were unusable at scale:

- FineZip reported **9.5 days** to compress 10 MB with LLMZip; llama-zip (Llama-3.1-8B) reaches 15.0x but takes **19 days per GB**; cmix v21 hits 9.4x at 18.6 h zip + 17.6 h unzip per GB.
- Unzip is the hard side: decoding is autoregressive — the decoder must recompute the *same* probabilities one token at a time.
- Portability trap: floating-point differences between machines break bit-exact decompression (ts_zip solves this too; some 2026 work instead tolerates zip/unzip probability mismatch).

## The three co-optimized layers (with ablation evidence)

ilogs = fast LM + compression engine + custom kernels; each ablation degrades measurably (8K segments, H100):

**1. Optimized LM.** Start from Qwen3-0.6B-Base (best existing model for the task), prune **28 → 13 layers** with distillation, fine-tune on 5.9B tokens (65 sources, 50% agent traces, decontaminated against eval). Four tricks: (i) most layers attend only to the last **53 tokens** (sliding windows, keeps cache size constant); (ii) a dictionary of **4,096 token pairs** lets one model step code two tokens; (iii) **integer weights/activations/cache** (int8 + fixed-point) → bit-exact archives on any machine (M5 Max archives matched H100 byte-for-byte); (iv) archive header lists used token ids → vocab pruning at test time. Ablation: replacing it with stock Qwen3-0.6B costs 26.65x slower unzip (5.8 h vs 19 min per GB).

**2. Compression engine (minimize LM forward passes).** Before the model sees text: JSON lines compacted; long exact repeats (≥48 tokens) become references; timestamps/hex/UUIDs/line numbers/number columns/base64 diverted to **LZMA side streams**; an n-gram mixture probe + LZMA fallback per frame. For the autoregressive unzip bottleneck: **speculative unzipping** — agent logs repeat commands, so when a command recurs the decoder drafts the up-to-8 tokens that followed it last time and the GPU verifies in one pass. GPU occupancy: split input into ≤16K-token segments and decode **thousands of segments batched at once** (longer segments = more context, fewer streams — the trade-off plotted along each ilogs curve).

**3. Custom Triton kernels.** Own inference engine (beat vLLM: vLLM ablation = 1.94x slower unzip): arithmetic coding **on the GPU** instead of passing probabilities to a CPU coder (~20% unzip gain); each unzip step is one CUDA graph with fused attention/norm/cache-write kernels; CPU does tokenizing/parsing/draft tables while GPU codes.

## Headline numbers (H100, 8 cores; benchmark mix = 3/4 agent logs, 1/4 enwik8)

| Compressor | Ratio | Zip/GB | Unzip/GB |
|---|---|---|---|
| ilogs-lm (16K seg) | 12.7x | 8 min | 12 min |
| ilogs-lm-long (16K) | 14.6x | 27 min | 1.7 h |
| paq8px -8 | 8.7x | 4.1 h | 3.9 h |
| cmix v21 | 9.4x | 18.6 h | 17.6 h |
| zstd -19 --long | 5.2x | 23 s | — |
| llama-zip (8B) | 15.0x | ~19 days | — |

Per file type (held-out): logs 20.3x, code 15.5x, JSON 14.3x, chat 13.8x, prose ~8.2x. At 10x ratio ilogs is **138x faster** than the fastest baseline reaching that ratio.

## When NOT to use it (author-stated limits)

- Still orders of magnitude slower than gzip/zstd — use only for **write-once, rarely-read** data (agent traces kept for security forensics). Fixed start-up cost (model load, ~400 MB integer model + token-pair table excluded from ratios) dominates small inputs; suits files of tens of MB+.
- Text-only. On numerical Loghub system logs it loses to bespoke log compressors (template/variable splitters: Logzip, LogReducer, LogShrink, Denum, LogLite).
- Weak on prose far from training distribution (Wikipedia 8.2x vs base Qwen 9.6x).
- CPU-only operation takes days per GB; a cheap GPU (even the M5 Max, ~11x slower than H100 but still faster than paq8px) is the practical floor.

Usage: `ilogs app.log` → `app.log.ilog`; `ilogs -d` restores byte-for-byte; `--long` for the high-ratio model (~7x slower); `-l` inspects header. Every frame stores length + CRC32 and decompression verifies both; versioned headers keep old archives readable after upgrades. Python/CLI package (Apache-2.0), models on Hugging Face (`imodels/ilogs-lm`, `imodels/ilogs-lm-long`).

## Related KB notes

- `explanation-coda-lossless-kv-cache-offloading.md` — same "exact integer arithmetic for reproducibility" theme
- `../../developer-tools-practices/io-performance/explanation-quadratic-log-rewrite-write-amplification.md` — agent log write amplification
- `../../ai-machine-learning/resource-optimization/` — cost-side optimization of agent fleets

## References

- [Voyage AI blog: Way faster lossless compression with LLMs](https://blog.voyageai.com/2026/12/15/way-faster-lossless-compression-with-llms/) (primary source)
- [voyage-ai/ilogs on GitHub](https://github.com/voyage-ai/ilogs) (code, CLI)
- [imodels/ilogs-lm model card](https://huggingface.co/imodels/ilogs-lm) (benchmark tables, training mix, limitations)

---
title: 'KV-Cache Quantization in llama.cpp (-ctk/-ctv): Why Q4 Keys Collapse, the
  64K Speed Paradox, and the Asymmetric Q8/Q4 Rule'
diataxis: Explanation
domain: AI-LLM
topic: LLM-Infrastructure
source: DEV.to Tech News
source_url: https://dev.to/woojinlim530/kv-cache-quantization-in-llamacpp-ctk-ctv-why-q4-keys-collapse-the-64k-speed-paradox--3i4j
date: 2026-12-17
keywords:
- knowledge-base
- LLM-Infrastructure
- AI-LLM
- explanations
---
# KV-Cache Quantization in llama.cpp (-ctk/-ctv): Why Q4 Keys Collapse, the 64K Speed Paradox, and the Asymmetric Q8/Q4 Rule

Two widespread assumptions about KV-cache quantization in `llama-server` are **wrong**: that `-ctk q4_0 -ctv q4_0` is "free VRAM", and that it makes decoding faster. Empirically (llama.cpp Discussion #23470), quantizing the **Key** cache to `q4_0` explodes mean perplexity from **7.99 → 1,589.95** (total output collapse), while quantizing only the **Value** cache (`-ctk q8_0 -ctv q4_0`) holds perplexity at **8.007 with 96.70% top-p token agreement**. And at 64K context, even the *safe* `q8_0` KV cache decodes at only **~56% of f16 speed**. The rule that falls out: **KV-cache quantization is a capacity tool, not a speed booster.**

## The asymmetric physics of K vs V

Why does 4-bit Values keep 96.7% of predictions while 4-bit Keys destroy coherence? (Activation geometry per the KIVI paper, arXiv:2402.02750 — see [arXiv:2402.02750](https://arxiv.org/abs/2402.02750)):

- **Keys have persistent channel-wise outliers.** A small fixed subset of feature channels carries magnitudes orders of magnitude above neighbors. `q4_0` quantizes blocks of 32 elements to 16 discrete levels: one outlier stretches the block scale so wide the other 31 channels collapse into noise. Keys feed the `Q·Kᵀ` softmax directly, so small errors distort *which historical tokens get attention* — the model loses code symbols, JSON keys, and earlier instructions.
- **Values are smooth and post-softmax.** Values are multiplied *after* `softmax(Q·Kᵀ)` has selected tokens. Averaging smooth Value vectors across attended positions naturally dampens 4-bit rounding noise.

Mnemonic: **Keys decide where the model looks; Values supply what it reads.** Corrupting Keys breaks retrieval; compressing Values trades a sliver of precision for half the memory.

![K vs V quantization asymmetry](kv-cache-ctk-ctv-asymmetry.svg)

## Exact numbers (8B-class GQA reference: 36 layers, 8 KV heads, head_dim 128)

Per token: `layers × kv_heads × head_dim × 2 (K+V) × bytes` → **144 KiB/token at f16**; a 64K context needs **~9.0 GiB KV at f16**, 4.8 GiB at `q8_0` (8.5 effective bits incl. block scales), 2.55 GiB at `q4_0` (4.5 bits).

| `-ctk` / `-ctv` | 64K VRAM saved | Mean PPL (ref 7.99) | Decode @64K vs f16 | Verdict |
|---|---|---|---|---|
| f16 / f16 | — | baseline | 100% | Use whenever KV fits in VRAM |
| q8_0 / q8_0 | −4.19 GiB (~47%) | 7.994 (98.02% top-p) | ~56% (~83% @8K) | Safe daily default when VRAM tight |
| q8_0 / q4_0 | −5.32 GiB (~59%) | 8.007 (96.70% top-p) | needs compiled FA kernel | Best memory/quality compromise |
| q4_0 / q4_0 | −6.45 GiB (~72%) | **1,589.95 (collapse)** | ~54–58% | Never for coding/JSON/reasoning |
| q4_0 / f16 | −3.22 GiB | 1,561.35 (collapse) | slower + broken | Worst of both worlds |

**The 64K Speed Paradox:** weight quantization speeds decode up because GEMV kernels are bandwidth-bound. Quantized KV is different — at deep contexts every generated token must **scan and dequantize the entire KV buffer inside the Flash Attention kernel**, so dequant compute overtakes bandwidth savings: `q8_0` decode drops to ~83% of f16 at 8K and ~56% at 64K. Still, 56% of GPU-resident speed beats **spilling layers to system DDR5, which costs 80–90%**. Switch to `q8_0` precisely when it prevents that spill; keep f16 if it fits with ~1.5 GB headroom.

## Production commands

Safe 24 GB baseline for 32K–64K coding agents:

```bash
llama-server \
  -m Qwen2.5-Coder-32B-Instruct-Q4_K_M.gguf \
  -ngl 99 -c 32768 -fa on \
  -ctk q8_0 -ctv q8_0 \
  --cache-reuse 256 \
  --host 127.0.0.1 --port 8080
```

Benchmark on your own GPU before trusting these ratios — dequant overhead vs bandwidth pressure is hardware-specific:

```bash
for kv in f16 q8_0 q4_0; do
  llama-bench -m Qwen2.5-Coder-32B-Instruct-Q4_K_M.gguf \
    -p 512 -n 128 -d 0,8192,32768 -ngl 99 -fa 1 \
    -ctk "$kv" -ctv "$kv" -r 3
done
```

Asymmetric `q8_0-q4_0` is **not in prebuilt CUDA binaries** (they compile symmetric FA pairs); add it at CMake time:

```bash
cmake -B build -DGGML_CUDA=ON \
  -DGGML_CUDA_FA_QUANTS="f16-f16;bf16-bf16;q8_0-q8_0;q8_0-q4_0;q4_0-q4_0"
cmake --build build --config Release -j
```

## Five failure modes

1. **`--ctk` (double dash)** → `error: invalid argument`. Short flags are single-dash `-ctk`/`-ctv`; long forms are `--cache-type-k`/`--cache-type-v`.
2. **K-quant names (`q4_k_m`, `q8_k`) are invalid for KV** — valid cache types: `f32, f16, bf16, q8_0, q4_0, q4_1, iq4_nl, q5_0, q5_1` (+`f8_e4m3` in recent builds).
3. **Quantized V requires Flash Attention** — `-fa auto` enables it automatically; forcing `-fa off` fails startup.
4. **Small/hybrid models degrade faster** — &lt;3B dense and sliding-window/hybrid families break under `q4_0` Values before 32–70B GQA models do; run a 10-prompt test (strict JSON tool call + long-context needle) before adopting `-ctv q4_0`.
5. **Unnecessary on MLA/Gated-DeltaNet architectures** — DeepSeek MLA (~0.040 GB/1K tok) and Qwen4 Gated DeltaNet + Sparse Attention (~0.021 GB/1K tok) already shrink KV 5–10×; f16 KV up to 32–64K costs under 1.5 GB there, so quantizing gains nothing and costs speed.

## References

- Original article: [KV-Cache Quantization in llama.cpp (localaihardware.dev guide)](https://localaihardware.dev/guides/kv-cache-quantization-q8-vs-q4-asymmetric-collapse-guide)
- KIVI asymmetric KV quantization paper: [arXiv:2402.02750](https://arxiv.org/abs/2402.02750)
- Perplexity measurements: llama.cpp Discussion #23470 (ggml-org/llama.cpp)
- Related in this KB: `explanation-kv-cache-memory-math-12-open-models.md`, `explanation-vram-budget-kv-cache-sizing-formulas.md`, `explanation-quantization-formats-gguf-gptq-awq.md`

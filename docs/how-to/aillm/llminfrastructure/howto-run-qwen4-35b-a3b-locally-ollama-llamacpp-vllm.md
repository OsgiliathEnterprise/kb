---
title: 'Running Qwen4-35B-A3B Locally: Ollama vs llama.cpp Engram Offload vs vLLM'
diataxis: How-to Guide
domain: AI-LLM
topic: LLM-Infrastructure
source: DEV.to Tech News
source_url: https://dev.to/1vp/running-qwen4-35b-a3b-locally-ollama-vs-llamacpp-engram-offload-vs-vllm-17f6
date: 2026-12-20
keywords:
- knowledge-base
- LLM-Infrastructure
- AI-LLM
- how-to
---
# Running Qwen4-35B-A3B Locally: Ollama vs llama.cpp Engram Offload vs vLLM

Qwen4-35B-A3B generates tokens fast because it is a 35B MoE with only **3B active parameters per forward pass** — yet naive setups still OOM on 16 GB or 24 GB GPUs, because the **20.5B Engram n-gram table** stays pinned in VRAM. The whole art of running this model locally is keeping that table out of GPU memory.

![Engine selection by hardware tier](qwen4-35b-a3b-engine-selection.svg)

## Why the Engram table breaks naive setups

Cross-checked against the Unsloth documentation (which confirms the automatic SSD offload saves over 30% of RAM/VRAM and that 3-bit GGUFs run on 18 GB RAM with the 20 GB Engram on SSD) and the GGUF split-shard layout: the model ships as a 35B MoE (3B active) backbone **plus a ~20.5B-value per-layer n-gram "Engram" table** (`per_layer_token_embd.weight`, 128 × 160,003,584) stored as file 2 of 2 in every quant (BF16: 40.96 GB, Q8_0: 21.76 GB, Q5_1: 15.36 GB, IQ4_NL: 11.52 GB). The recommended 4-bit file is a ~36 GB download needing roughly 25 GB of combined VRAM+RAM — only viable on consumer GPUs if the Engram shard is served from NVMe via mmap, not pinned in VRAM. The `-ot per_layer_token_embd=CPU` flag targets exactly that tensor.

## Engine selection

| Engine | When to use |
|---|---|
| **Ollama** | Fastest one-command setup on desktop GPUs / unified memory; `ollama ps` immediately shows the GPU vs CPU split |
| **llama.cpp** (`llama-server` + Unsloth Dynamic GGUF) | Best control over `mmap`, lazy loading, and offloading the Engram table onto fast NVMe |
| **LM Studio** | Graphical wrapper around the same GGUF runtime for quick local testing |
| **vLLM** | Multi-user serving with prefix caching and FP8 weights on 40 GB+ GPUs |

## Launch commands

### 1. Ollama (quick start)

```bash
OLLAMA_CONTEXT_LENGTH=64000 ollama serve
ollama run jetelain/Qwen4-35B-A3B:q4
ollama ps
```

### 2. llama.cpp with Engram SSD offload (saves ~35% weight VRAM)

```bash
llama-server -hf unsloth/Qwen4-35B-A3B-GGUF:UD-Q4_K_M \
  -ngl 999 -c 131072 -b 2048 \
  --load-mode mmap --lazy-mode on -ot per_layer_token_embd=CPU \
  --spec-type draft-mtp --spec-draft-n-max 2 \
  --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0.0
```

The key flags are `--load-mode mmap --lazy-mode on -ot per_layer_token_embd=CPU`: they keep the 20.5B n-gram table out of scarce VRAM so the active layers and the long-context KV cache fit comfortably. The Unsloth GGUF repo's Engram README confirms this split-shard layout (file 1 = MoE/attention weights, file 2 = Engram table) and the SSD-offload workflow.

### 3. vLLM (40 GB+ serving)

```bash
vllm serve Qwen/Qwen4-35B-A3B-FP8 \
  --trust-remote-code --enable-prefix-caching \
  --tensor-parallel-size 1 --max-model-len auto \
  --kv-cache-dtype nvfp4 --attention-config.indexer_kv_dtype fp8 \
  --enable-auto-tool-choice --tool-call-parser qwen4 --reasoning-parser qwen4
```

## First-run troubleshooting matrix

| Symptom | Likely cause |
|---|---|
| OOM on 16/24 GB GPU | Engram table pinned in VRAM — use mmap + CPU offload of `per_layer_token_embd` |
| Unknown architecture error | Engine build too old for the Engram/MTP architecture — upgrade llama.cpp or vLLM |
| Tool-call HTTP 400 | Missing `--enable-auto-tool-choice --tool-call-parser qwen4` on vLLM |
| Missing projector | Multimodal variant loaded on an engine build without the vision projector |

## Related notes

- `AI-LLM/Ollama/howto-prevent-ollama-silent-cpu-fallback.md` — diagnosing silent CPU fallback with `ollama ps`
- `ai-machine-learning/resource-optimization/` — general VRAM budgeting
- `AI-LLM/LLM-Infrastructure/explanation-janas-moe-ssd-streaming-llm-inference.md` — same MoE-SSD-streaming idea in another engine

## References

- [Running Qwen4-35B-A3B Locally — DEV.to original](https://dev.to/1vp/running-qwen4-35b-a3b-locally-ollama-vs-llamacpp-engram-offload-vs-vllm-17f6)
- [Unsloth: Qwen4 35B-A3B — How to Run Locally](https://unsloth.ai/docs/models/qwen4)
- [Unsloth Engram shard README (unsloth/Qwen4-35B-A3B-GGUF on Hugging Face)](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/blob/main/engram/README.md)

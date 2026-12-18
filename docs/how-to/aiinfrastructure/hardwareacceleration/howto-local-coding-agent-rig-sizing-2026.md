---
title: 'Sizing a Local Coding-Agent Rig in 2026: Model Floors per Workload Tier, GPU
  Tiers, and Three Config Mistakes That Make Agents Look Dumb'
diataxis: How-to Guide
domain: ai-infrastructure
topic: hardware-acceleration
source: DEV.to Tech News
source_url: https://dev.to/woojinlim530/local-coding-agents-in-2026-minimum-usable-models-exact-hardware-tiers-where-small-models-break-fai
date: 2026-12-17
keywords:
- knowledge-base
- hardware-acceleration
- ai-infrastructure
- how-to
---
# Sizing a Local Coding-Agent Rig in 2026: Model Floors per Workload Tier, GPU Tiers, and Three Config Mistakes

"Coding" is not one workload for a local model. A 3B model that feels snappy for tab-autocomplete collapses inside an autonomous agent (Cline, Roo Code, Aider): malformed JSON tool calls, hallucinated file paths, broken unified diffs. This note distills the tested model floors and hardware tiers, plus the llama.cpp settings that silently sabotage otherwise-good setups.

## Step 1 — Identify your workload tier and its model floor

| Tier | Real workload | Minimum usable model | Where smaller breaks | Minimum smooth hardware |
|---|---|---|---|---|
| 1. Inline autocomplete (FIM) | &lt;150 ms tab completion | 3B–7B (Qwen2.5-Coder-3B/7B, Q4–Q8) | &lt;1.5B misses local variable types | 8–12 GB GPU (RTX 3060 12 GB) or 16 GB Mac |
| 2. Single-file chat & tests | Explain code, unit tests, guided edits | 14B (Qwen2.5-Coder-14B Q4_K_M, DeepSeek-R1-Distill-14B) | 7–8B drops edge cases in multi-function files | 16 GB GPU + 32 GB RAM |
| 3. **Real multi-file coding agents** | Cline/Aider/Roo tool loops, diffs, terminal fixes | **30–35B MoE or 32B dense** (Qwen4-35B-A3B, Qwen3-Coder-30B-A3B, Qwen2.5-Coder-32B Q4_K_M) | ≤14B breaks diff formatting, repeats failed tool calls, forgets file state past 12K | **24 GB GPU + 32–64 GB RAM** |
| 4. Heavy repo / long context | 64K–128K multi-module refactors | 35B MoE @ Q8 / 70B+ dense (Llama 3.3 70B, GPT-OSS 120B) | 24 GB cards run out of KV headroom past 32K | RTX 5090 32 GB, 2× RTX 3090 (48 GB), or 64–128 GB Mac Studio |

**The honest floor for a productive autonomous agent is Tier 3.** Do not expect an 8B/14B to replace a cloud coding agent — it spends more time apologizing for broken search-and-replace blocks than writing code.

## Step 2 — Prefer 30–35B hybrid MoE; it changed the cost equation

A 32B dense model (Qwen2.5-Coder-32B Q4_K_M, ~20 GB weights) on an RTX 3090 (936 GB/s) decodes ~35–42 tok/s — usable, but 25 s per turn across a 10-step debug loop drags. Hybrid MoE models like **Qwen4-35B-A3B** (3B active params/token, Gated DeltaNet + sparse attention, ~**0.021 GB KV per 1K tokens**) stream only ~2.0 GB of active weights per token: **115–150+ tok/s on a used RTX 3090**, 210+ tok/s on RTX 5090, and &lt;0.5 GB KV at 32K context with Q8_0 KV — fully GPU-resident on 24 GB.

## Step 3 — Match budget to a PC tier

1. **Entry coding helper (~US$700):** Ryzen 5 7600 + RTX 3060 12 GB + 16–32 GB DDR5 → Tier 1 FIM; Qwen4-35B-A3B only with DDR5 offload at ~15–24 tok/s.
2. **Sweet-spot agent rig (~US$1,350–1,600):** Ryzen 5 7600 + **used RTX 3090 24 GB** + 32–64 GB DDR5 + 850 W PSU → 32B–35B fully in VRAM at 16–32K context; best performance-per-dollar today.
3. **No-compromise long context (~US$2,900+):** RTX 5090 32 GB (1,792 GB/s) + 64 GB DDR5, or 64–128 GB Apple Silicon Mac Studio (unified memory avoids VRAM cliffs at 64–128K; prefer M4 Max 546 GB/s / M3 Ultra 800 GB/s — base M-series at 100–150 GB/s feels sluggish on dense 32B).

## Step 4 — Fix the three silent config killers before blaming the model

1. **Context left at 4K/8K.** Coding agents inject 3,000–6,000 tokens of system instructions + tool JSON schemas *before your first message*; the runtime silently truncates the schema → endless broken tool calls. Always `-c 32768` (minimum 16384).
2. **Crushing the model below Q4_K_M to fit VRAM.** Q2_K/IQ3_XXS destroys strict JSON syntax, indentation, and diff line-matching. A clean Q4_K_M of a smaller model beats a crushed Q2 of a bigger one on agent benchmarks.
3. **Forgetting Flash Attention, KV quant, and prefix reuse.** Without `-fa -ctk q8_0 -ctv q8_0 --cache-reuse 256` every agent turn re-prefills the whole conversation and risks KV spilling out of VRAM. (Why `q8_0` and never `q4_0` for Keys: see `explanation-kv-cache-quantization-ctk-ctv-asymmetric-collapse.md` in AI-LLM/LLM-Infrastructure.)

Production reference command for a 24 GB rig:

```bash
llama-server \
  -m Qwen4-35B-A3B-Q4_K_M.gguf \
  -ngl 99 -c 32768 -fa \
  -ctk q8_0 -ctv q8_0 \
  --cache-reuse 256 \
  --temp 0.2 \
  --host 127.0.0.1 --port 8080
```

If the agent repeats the same failed file edit: confirm `-c ≥ 32768` (schema truncation) and drop `--temp` to 0.1–0.2 so JSON arguments and diff headers stay deterministic.

## What each memory tier unlocks (enriched 2026-12-18 by KB Zookeeper, from the source guide's sizing matrix)

| Memory tier | Unlocks | Model class | Context |
|---|---|---|---|
| 16 GB VRAM | FIM autocomplete + RAG | 8B–14B Q4_K_M | 16K–32K |
| 24 GB VRAM | Daily IDE coding agent | 32B dense / 35B MoE | 32K (Q8 KV) |
| 32 GB VRAM | Multi-file refactor + batch | 32B Q5–Q6 / 35B MoE | 64K–128K |
| 64–128 GB unified | Reasoning + local vaults | 70B–120B+ Q4/Q8 | 64K–256K |

Assumes full-VRAM or unified-memory placement (no slow DDR4/DDR5 spill) and quantized KV for long-context agent sessions.

**Can a 16 GB GPU (RTX 5060 Ti / 4060 Ti 16 GB) run a coding agent?** Yes for Tier 2 (14B at 32K), and surprisingly well for Qwen4-35B-A3B with **partial DDR5 offload at ~28–42 tok/s** (only 3B params are active per token) — but 100% GPU-resident 32–35B still needs 24 GB (used 3090 or 4090).

**Tier 4 alternatives beyond the RTX 5090 / Mac Studio:** RTX 4090 24 GB is a used-market stand-in for the 3090 at higher bandwidth; a **NVIDIA DGX Spark** (128 GB unified) is the vendor-ecosystem path for 70B–120B long-context; the no-compromise desktop build should spec a **1000 W ATX 3.1 PSU** with the 5090. For Tier 2, the RTX 5060 Ti / 5070 Ti 16 GB cards have superseded older 16 GB cards. On the no-compromise rig the 35B MoE leaves headroom for a **2B MTP speculative-decoding head** plus 128K context simultaneously.

Verify any claim in this note against your own hardware with `llama-bench` (ships with llama.cpp) rather than trusting published tok/s figures.

## References

- Original article: [Local Coding Agents in 2026 (localaihardware.dev guide)](https://localaihardware.dev/guides/local-coding-agent-minimum-models-and-hardware-tiers-2026)
- VRAM/KV sizing calculator: [Local AI Hardware Lab Calculator](https://localaihardware.dev/)
- Related in this KB: `explanation-vram-budget-kv-cache-sizing-formulas.md` (AI-LLM/LLM-Infrastructure), `explanation-kv-cache-quantization-ctk-ctv-asymmetric-collapse.md`, `explanation-bigrabbit-concurrent-local-moe-serving.md`
- Upstream primary sources: [llama.cpp (ggml-org, GitHub)](https://github.com/ggml-org/llama.cpp) · [llama-bench](https://github.com/ggml-org/llama.cpp/tree/master/tools/llama-bench) · [Hugging Face model cards](https://huggingface.co/models)

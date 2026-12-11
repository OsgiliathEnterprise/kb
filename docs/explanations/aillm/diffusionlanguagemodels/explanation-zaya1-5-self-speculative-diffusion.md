---
title: 'ZAYA1.5-8B-Diffusion: Single-Forward Self-Speculative Decoding with a Shared
  Draft Canvas'
diataxis: Explanation
domain: AI-LLM
topic: diffusion-language-models
source: HackerNews
source_url: https://www.zyphra.com/our-work/zaya1.5-8b-diffusion
date: '2026-12-11'
keywords:
- knowledge-base
- diffusion-language-models
- AI-LLM
- explanations
---
# ZAYA1.5-8B-Diffusion: Single-Forward Self-Speculative Decoding

## Overview
Zyphra's **ZAYA1.5-8B-Diffusion** (10 Dec 2026) is a **self-speculative diffusion language model**: 8.8B total / 1.3B active parameters. One set of weights drafts a token block with masked diffusion and verifies it autoregressively **in the same forward pass**, decoding up to **2.1× faster** than autoregressive decoding **with the same output distribution**. Trained for agent work: **61.1% SWE-bench Verified**, 54.6% WorkBuddy Coding, 60.4% WorkBuddy Office — on par with models 3–4× its size (Nemotron 3.5 Lightning, LFM2.5-24B-A2B). Apache 2.0, day-0 vLLM support (NVIDIA Blackwell, H200, DGX Spark, AMD MI355X).

## The decoding loop (see diagram: explanation-zaya1-5-self-speculative-diffusion.excalidraw)
Speculative decoding splits generation into drafting and verifying; most systems (e.g. DFlash) use a **separate** draft model. ZAYA1.5 drafts for itself (TiDAR training setup):

1. **Current draft group**: one committed anchor token + **7 drafted tokens**, read causally; the model checks each against its own next-token distribution and accepts up to the first rejection.
2. **Shared canvas**: **16 mask tokens** placed after the committed text attend to committed text and each other (bidirectional), but **not** to the unverified draft; one diffusion step predicts a token for every canvas position. One canvas serves **every acceptance length** — earlier single-forward designs (TiDAR, Nemotron-Labs-Diffusion) prepared a separate pre-draft per length, and Zyphra measured the extra positions cost more than the saved pass.
3. **Commit**: if _A_ of 7 drafts are accepted, commit those plus one verifier correction/bonus token; the next draft comes from canvas positions _A_+1 onward. Average: **2.2/7 accepted → 3.2 tokens committed per pass**.
4. **Markov head correction**: one-step diffusion samples positions independently (factorized approximation) and canvas states predate the commit decision, so a small Markov head (à la DSpark) adjusts each drafted token's logits given its predecessor — restoring local dependence without another backbone pass, keeping acceptance high at temperature 1.

**Why agents benefit disproportionately**: agent output is repetitive — across five open models and eight agentic suites, **17–65% of generated tokens fall inside spans of ≥8 tokens already seen in the session** (identifiers, arguments, tool-output values). Acceptance is ~2.6 tokens/pass on new text, ~5 on repeated text, ~7 inside long repeats (max 8).

## Training: ZAYA1 → ZAYA1.5
Same architecture and base checkpoint; the post-training changed:
1. **Continued pretraining** (TiDAR setup): next-token prediction **plus** cross-entropy on fully-masked blocks appended to the sequence; causal attention over the prefix, bidirectional within the block; causal path trained jointly for stability.
2. **Agentic midtraining**: repo-level code, diverse agent sessions, long-context reasoning; emphasis on harness diversity and trace quality.
3. **RL scaled to multi-hour SWE/terminal sessions**, enterprise agentic work, STEM/puzzle reasoning. Entirely open-source + self-generated synthetic data; no vendor tasks.

## Throughput and demos
- Measured on 478 agentic/reasoning prompts up to 32k tokens: **~1,200 tok/s single-stream** and **>25,000 decode tok/s at 128 concurrency on one B200**; 1.7–2.1× over AR from 1–64 concurrent requests. Triton kernels ported to B200-native with NVIDIA.
- Bulk-agent demos: solves **87/100** simulation tasks (Qwen3.5-4B+DFlash: 38), reproduces **132/171** real bugs across six Python libraries in 18 min, closes **17/20** month-end books on real HMRC/Irish government payment data.

## Interpretation
Self-speculation removes the draft-model memory tax of classic speculative decoding, making fast diffusion decoding practical for MoE models; the "shared canvas" is the key scheduling innovation. The repetition statistics suggest agentic harnesses (tool loops, retries) are the ideal workload for diffusion LMs — block independence is nearly free when tokens are already predictable from context.

## References
- Announcement: [Zyphra — ZAYA1.5-8B-Diffusion](https://www.zyphra.com/our-work/zaya1.5-8b-diffusion)
- Weights: [Hugging Face — Zyphra/ZAYA1.5-8B-Diffusion](https://huggingface.co/Zyphra/ZAYA1.5-8B-Diffusion)
- TiDAR training setup: [arXiv 2511.08923 — *TiDAR: Think in Diffusion, Talk in Autoregression*](https://arxiv.org/abs/2511.08923) (submitted 2025-11-12, published MLSys 2026; drafts via fully-masked one-step diffusion + AR rejection sampling in one forward pass, 4.71×/5.91× throughput over Qwen2.5-1.5B/Qwen3-8B AR baselines; its per-length pre-draft slots are exactly what ZAYA1.5's shared canvas replaces. Note TiDAR's own caveat: unlike classic speculative decoding, diffusion drafting does not guarantee output identical to the AR base model)
- Related in vault: `AI-LLM/diffusion-language-models/` (block diffusion notes), `cloud-infrastructure/llm-serving/`

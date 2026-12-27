---
title: 'Superintelligence-1: deep-and-thin 72.9M transformer and evaluation caveats'
diataxis: Explanation
domain: ai-machine-learning
topic: dl-architectures
source: HackerNews
source_url: https://github.com/CyberTofue/Superintelligence-1
date: '2026-12-26'
keywords:
- knowledge-base
- dl-architectures
- ai-machine-learning
- explanations
---
# Superintelligence-1: deep-and-thin 72.9M transformer and evaluation caveats

The CyberTofue repository describes Superintelligence-1 v1.1.0 as a 72.9M-parameter, 20-layer transformer with `d_model=512`, grouped-query attention (8 query heads and 2 KV heads), and a 2,048-token context. Its architecture uses block attention residuals across five depth blocks, Sandwich RMSNorm, SwiGLU with `d_ff=1408`, tied embeddings, dual-base RoPE (10k local and 100k global), and a hybrid attention pattern with sliding-window layers of 1,024 tokens plus a global layer every fourth layer. Logits are softly capped at 30.

The repository reports pretraining on 20B tokens followed by supervised fine-tuning and SAPO/GRPO reinforcement learning; v1.1.0 adds multi-turn polish. It reports GSM8K at 18.95% pass@1 and 23.58% with eight-try voting. For MATH-500, it reports 4.00% pass@1, 7.20% maj@8, and 19.00% pass@8.

These scores do not independently support a broad claim that the model beats larger or frontier systems. The harness, prompting, and data contamination still need scrutiny. Treat architecture and benchmark figures as repository-reported until reproduced.

## Supply-chain caution

The serving instructions use `trust_remote_code=True` and third-party vLLM and llama.cpp branches. Pin the exact repository and model revision, inspect custom code, and run in an isolated environment before relying on the model.

## References

- [CyberTofue/Superintelligence-1 repository](https://github.com/CyberTofue/Superintelligence-1)
- [Hugging Face: plasmova/Superintelligence-1](https://huggingface.co/plasmova/Superintelligence-1)

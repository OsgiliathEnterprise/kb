---
title: 'Quantization Scientist: Agent-Driven Discovery of Optimized Quantization Recipes
  for LLM Serving'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: Quantization Scientist: Agent-Driven Discovery of Optimized Quantization
  Recipes (arXiv:2612.12957)'
source_url: https://arxiv.org/abs/2612.12957
date: 2026-12-09
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- how-to
---
# Quantization Scientist: Agent-Driven Discovery of Optimized Quantization Recipes for LLM Serving

## Objective

Produce the best **deployment-time quantization recipe** (which quantization scheme, in which configuration, applied to which parts of the model) for a given LLM under a latency budget — without hand-tuning. QScientist (Red Hat AI) replaces manual recipe selection with a multi-agent search loop that evaluates candidates against accuracy targets, latency budgets, and hardware-specific throughput/quality trade-offs.

**Authors**: Alexandros Kouris (Red Hat AI). arXiv:2612.12957, 8 Dec 2026, cs.AI.

## Why This Is Hard

Quantization is the standard latency/memory/cost lever for serving, but recipes are *coupled design choices* — scheme × configuration × model location — and the optimum shifts with deployment target and hardware. Existing automation still needs human intervention for scheme selection and hyperparameter tuning. The search space explodes combinatorially.

## Procedure (QScientist's Loop)

1. **Ground the search in hardware measurements.** Use the vLLM batch-throughput benchmarking methodology to measure how candidate quantization recipes actually behave on the deployment hardware (throughput vs. quality curves).
2. **Run a multi-agent search over the recipe space.** Specialised agents explore the coupled space of quantization scheme, configuration, and application location; each candidate is scored against the accuracy target, the latency budget, and hardware measurements.
3. **Emit a deployment-ready recipe** for the target stack. Recipes are released for **vLLM** and **llm-compressor**, covering both post-training quantization (PTQ) and quantization-aware training (QAT).

## Results

| Test | Setup | Finding |
|---|---|---|
| Held-out recipe search benchmarks | 27 benchmark models | QScientist **consistently identifies the optimal recipe** when one exists in the search space |
| End-to-end case study | GPT-OSS-120B | The agent-tuned PTQ recipe delivers **4.4% lower median TTFT** than the standard llm-compressor PTQ recipe |

## Verification Checklist

- [ ] Latency budget and accuracy target stated up front (they drive the search).
- [ ] Benchmark run on the *deployment* hardware (vLLM batch-throughput methodology), not a proxy GPU.
- [ ] Chosen recipe reproducible via the released vLLM / llm-compressor artifacts.

## Relevance to Our Domain

Our llm-serving topic already covers serving engines and quantization quality collapse; this adds a workflow pattern — **agents optimizing the serving stack itself** — with a concrete, adoptable artifact: released recipes for vLLM/llm-compressor. The GPT-OSS-120B TTFT result (4.4% over the stock recipe) shows the practical, if modest, gains of automated recipe search versus hand-tuned defaults.

## References
- Paper: https://arxiv.org/abs/2612.12957
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.12957
- Related in vault: Quantization Quality Collapse, Token Optimization for LLM Serving

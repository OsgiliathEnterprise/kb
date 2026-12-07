---
title: 'USC AIHub: Design and Empirical Characterization of Shared Generative AI Infrastructure
  for Higher Education'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: arXiv
source_url: https://arxiv.org/abs/2612.06141
date: 2026-12-06
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# USC AIHub: Design and Empirical Characterization of Shared Generative AI Infrastructure for Higher Education

## Overview
USC AIHub is a university-hosted generative AI service built to serve growing campus demand under constrained GPU capacity, service governance, and model-integration limits. The paper documents both the stack design and an empirical characterization across four representative workload families, making it a useful reference blueprint for small-cluster shared-LLM deployments (it maps directly onto on-prem GPU node + gateway architectures).

## Stack (reference detail)
| Layer | Component |
|---|---|
| Frontend | Open WebUI |
| Gateway / governance | LiteLLM |
| Local model runtime | Ollama |
| High-throughput serving | vLLM |
| Hardware | Single server, 4× NVIDIA H100 |

## Evaluated Workload Families & Headline Numbers
- **Academic QA (MMLU, 1,500 requests, 5 models):** Nemotron 92.7% end-to-end task success; GPT-OSS-20B 91.3% with median latency 0.62 s.
- **Agentic programming:** direct GPT-OSS-20B generation passes 92.1% of HumanEval, outperforming the evaluated Codex configurations while using substantially less runtime and fewer reported tokens in the first Codex run.
- **RAG:** success rises 93.9% → 99.0% on knowledge-covered SciQ questions, and 14.6% → 53.1% on recent institutional-document questions (under provisional AI-assisted grading).
- **Multimodal:** both evaluated models answer all 360 controlled synthetic visual questions correctly, and abstain appropriately when visual evidence is missing and abstention is allowed.
- **Concurrency (vLLM backend only):** 16.8× output-token throughput scaling from concurrency 1→64, with growing time-to-first-token; gateway overhead excluded from this figure.

## Decision-Relevant Takeaways
- Throughput scales near-linearly with server-side concurrency limits, but TTFT degrades — capacity planning must track both.
- RAG's benefit is workload-dependent: near-saturated on covered knowledge, transformative on out-of-corpus institutional content.
- A modest single-node 4×H100 cluster with an Open WebUI/LiteLLM/Ollama/vLLM stack can cover QA, coding, RAG, and multimodal service families for an institution.

## Relevance to Our Domain
A rare end-to-end, open empirical characterization of a self-hosted LLM platform: concrete component choices, benchmark numbers, and trade-offs across correctness, coverage, retrieval and inference efficiency — directly reusable for our own on-prem LLM serving and capacity-planning notes.

## References
- Paper: https://arxiv.org/abs/2612.06141
- Related in vault: [[example-bare-metal-qwen3-24kb-assembly-os]], [[explanation-adaptive-optimizer-generative-inference-llms]]

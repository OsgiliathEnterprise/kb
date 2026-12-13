---
title: 'USC AIHub: Design and Empirical Characterization of Shared Generative AI Infrastructure
  for Higher Education'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: 'arXiv: USC AIHub: Design and Empirical Characterization of Shared Generative
  AI Infrastructure (arXiv:2612.06141)'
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

## Deeper Detail (KB enrichment 2026-12-09, from paper full text v2)
- **Institution:** University of **South Carolina** (Columbia, SC — "USC" here is University of South Carolina, not Southern California). v1 2026-12-03, v2 2026-12-04; cs.AI/cs.CL.
- **GPU layout (single Lenovo server, 4×H100 80GB):** GPU0 = GPT-OSS-20B on vLLM (coding/API); GPUs 1–2 = Ollama-hosted Qwen, Nemotron, Gemma, Llama; GPU3 hosted a ComfyUI/FLUX image-generation stack, **discontinued for resource demand** — no throughput claims made for it. LiteLLM policy functions (budgets, content controls) configured but **not independently audited**.
- **MMLU full picture (300 Q/model, 6 subjects):** metrics are separated into coverage / conditional accuracy / end-to-end task success: Nemotron 33B 92.7% success (1.38 s med); GPT-OSS-20B 91.3% (0.62 s); Qwen 35B highest conditional accuracy 95.6% but only 87.7% success (91.7% coverage — malformed/failed responses count as failure); Llama 3.1 8B fastest (0.30 s) but 47.7%. Lesson: nominal accuracy ≠ deployable success; track coverage and latency per model.
- **Agentic coding is expensive on small tasks:** direct GPT-OSS-20B 151/164 HumanEval (92.1%, median 1.35 s, ~752 tokens/task) vs Codex on the same vLLM backend 68/164 (41.5%, median 23.0 s, ~189k reported tokens/task, ~7 tool events/task); a second Codex run reached 47.6%, showing high run-to-run variance. Caveats the paper stresses: Codex input tokens include cached context; HumanEval's small standalone functions may not reward agentic repo navigation.
- **SciQ RAG design:** 300 questions = 99 covered (passage in corpus) + 201 outside-corpus; "expected-document hit" is a retrieval diagnostic, not proof the model used the evidence. Institutional-doc benchmark: 96 questions over six 2026 university documents incl. 12 intentionally unanswerable; grading is provisional ChatGPT-based semantic review, not human-validated.
- **Concurrency test boundaries:** `vllm bench serve` (2026-10-30), 1024 in / 256 out synthetic tokens, concurrency caps &#123;1..64&#125;, single un-warmed runs, bypasses LiteLLM/Open WebUI — backend-only; client-side concurrency caps are not counts of distinct users.
- **Explicit scope limits:** pilot single-node characterization, not a multi-node scalability or learning-outcomes study; artifact repository still in preparation.

## References
- Paper: https://arxiv.org/abs/2612.06141 (v2)
- Related in vault: [[example-bare-metal-qwen3-24kb-assembly-os]], [[explanation-adaptive-optimizer-generative-inference-llms]]

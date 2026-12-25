---
title: 'ALICE (Project Alicization) — Modular Full-Duplex Voice Agent Runtime: Architecture
  & Benchmarks'
diataxis: Explanation
domain: ai-infrastructure
topic: agent-infrastructure
source: arXiv (2612.28911)
source_url: https://arxiv.org/abs/2612.28911
date: 2026-12-20
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- explanations
---
# Reference: ALICE — Modular Full-Duplex AI Companion (Project Alicization Technical Report)

## Overview
Technical report of **ALICE**, an open-source (Apache-2.0) modular voice-agent runtime tackling the core tension of full-duplex assistants: sub-second interruption handling vs. multi-second reasoning and tool use. Its design bets: draft speech *speculatively*, hold external side effects until the user yields the floor, and delegate long jobs to coding agents (Claude Code / Codex) over the **Agent Client Protocol (ACP)**.

## Architecture Highlights
| Component | Design choice |
|---|---|
| Turn taking | Speculative speech drafting; **external writes deferred until the user yields the floor** (side-effect gating) |
| Long tasks | Delegation to Claude Code / Codex via **ACP** |
| Audio understanding | Optional Qwen3-Omni-30B-A3B-Instruct branch (ALICE-Omni) |
| Memory | ALICE Memory Fast: **CPU-only, zero online LLM calls**, 26.5 ms p50 |
| TTS | Fine-tuned expressive multilingual TTS (emotion-tagged) |
| Weights | Non-commercial speech weights on Hugging Face; runtime on GitHub |

## Benchmark Reference Table

| Benchmark / metric | ALICE score |
|---|---|
| Full-Duplex-Bench — interruption response | **90.5%** (highest reported) |
| FDB — disfluent tool pass@1 | **72.0%** |
| FDB v1–v3 — live dialogue | **4.212/5** (official Gemini-2.5-Flash judge) |
| First audio latency (answered turns) | **0.589 s p50** |
| Big-Bench Audio (thinking on) | 96.4% |
| τ-Voice v1 (all 278 tasks, DeepSeek API backend) | 83.4% avg |
| MMAU / MMAR / MMSU (ALICE-Omni) | 74.3% avg; 52.2% AudioMC |
| LoCoMo10 memory | 77.08% (GPT-4o-mini), 81.23% (GPT-4.1-mini) |
| Proactive cases (live, 40 cases) | 40/40 vs 45.0% matched ablation |
| TTS emotion2vec+ trilingual accuracy | 68.1–82.1% (from 5.0–17.9% base) |

## Key Contribution
- A production-shaped argument that **modularity beats end-to-end** for full-duplex assistants: interruption handling, reasoning depth, memory, and TTS are separately upgradeable.
- Side-effect gating ("hold external writes until floor yield") as the safety primitive for voice agents that act on the world.
- CPU-only, zero-LLM-call memory path that still reaches competitive LoCoMo scores — a data point against the assumption that agent memory needs an LLM in the retrieval loop.
- All numbers are *reported* figures from the team's own submission runs; judge model and backend (DeepSeek trial) are disclosed, which helps reproducibility.

## Relevance to Our Domain
A concrete open-source blueprint for voice-capable agent infrastructure: the ACP delegation pattern, speculative drafting + write deferral, and the latency/score trade-offs above are directly reusable when designing conversational agent runtimes. Cross-reference: DuplexKV (arXiv:2612.29415) addresses the KV-cache cost side of the same full-duplex regime.

## References
- Paper: https://arxiv.org/abs/2612.28911
- Code: https://github.com/kkcc-1/Alicization — Weights: https://huggingface.co/kkcc-x/Alice-Live
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.28911

---
title: 'FrontierCutBench: End-to-End Benchmark of AI Agents for Professional Video
  Editing and Creation'
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: 'arXiv: FrontierCutBench: Benchmarking AI Agents for Professional Video Editing
  and Creation (arXiv:2612.29424)'
source_url: https://arxiv.org/abs/2612.29424
date: 2026-12-20
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# FrontierCutBench: Video-Editing Agents, End-to-End

## What it is
A benchmark (Liu et al., arXiv:2612.29424, 2026-12-17) for agents that must **close the full video-production loop**: comprehend raw multimodal footage, plan cuts, invoke code or editing tools, and render a finished video — versus prior benchmarks that isolate visual subtasks, short-clip diffusion edits, or text-only proxies.

## Design
- **225 real-world tasks**, **9 categories**: everyday post-production on short-to-long audiovisual footage + frontier **Code2Video** and programmatic creation; editable project delivery, analyzable evaluation protocol.
- Three tiers by ground-truth determinacy:
  - **L1 Deterministic** — graded programmatically against exact targets;
  - **L2 Reference-Guided** — reference checks + independent defect deduction;
  - **L3 Open-Ended** — evidence-grounded rubrics calibrated to human judgment.

## Headline results
- **13 agents evaluated; none reaches 60/100 overall.**
- Leading tier: **Manus 2.0** (overall #1, creative narrative editing), **GPT-6.3-astra** (exact restoration + Code2Video synthesis), **Gemini 4 Neon** (balanced cross-tier execution).
- Across most agents, **programmatic video creation outpaces real-footage post-production and long-horizon cutting** → the decisive bottlenecks are **fine-grained spatiotemporal precision** and **sustained narrative control**.

## Relevance to Our Domain
- Agentic-LLM capability assessment: an example of **tiered ground-truth determinacy** (L1→L3) as an eval-design pattern reusable for any tool-using agent benchmark (compare the KB's FrontierCut-unrelated agent-eval notes).
- Cautionary data point for claims of "video-ready" agents: universal sub-60/100 scores.

## Verification
- Metadata + abstract verified via arXiv API 2026-12-20. An earlier enricher draft reframed this paper as an "information bottleneck" benchmark with "300 tasks" — fabricated; the paper is a video-editing benchmark with 225 tasks (see run report of 2026-12-20).

## References
- Paper: https://arxiv.org/abs/2612.29424

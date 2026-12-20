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
- **13 agents evaluated; none reaches 60/100 overall.** Best: **56.82**; top three within 1 point; 7 of 13 systems below 41.
- Leading tier: **Manus 2.0** 56.82 (overall #1, creative narrative editing; Native App harness), **GPT-6.3-astra** 56.79 (exact restoration + Code2Video synthesis; Codex harness), **Gemini 4 Neon** 55.87 (balanced cross-tier execution; Antigravity harness). Rest: GPT-6.2-astra 48.41, Claude Opus 5.5 47.14 (Claude Code), GPT-6.2-sol 46.92, GLM-5.4 40.49, Kimi-K3.1-Pro 40.45, Qwen4-Max 39.57, DeepSeek-v4.1-Flash 38.24, Hunyuan-4 32.69, ChatCut 32.48, CapCut EditPilot 4.03. All 13 ran identical briefs with read-only source media.
- Across most agents, **programmatic video creation outpaces real-footage post-production and long-horizon cutting** → the decisive bottlenecks are **fine-grained spatiotemporal precision** and **sustained narrative control**.

## Task taxonomy (per-category means out of 100)
- **L1 Deterministic (90 tasks)**: P01 Event Extraction (23.50 — weakest overall), P02 Human Matting (35.49), P03 Video Restoration (34.96).
- **L2 Reference-Guided (90 tasks)**: P04 Motion Replication (69.82 — strongest; Code2Video), P05 Interview Fine Cut (33.07), P06 Music-Beat Editing (41.33).
- **L3 Open-Ended (45 tasks)**: P07 Multi-Cam Directing (44.87), P08 Long-Form Summary (37.01), P09 Document-to-Video (53.71; Code2Video).
- Source footage runs **20 minutes to 4 hours**; cuts must keep audio in sync (beat alignment, single track across camera switches). Overall = mean of the nine categories, so each tier counts equally. Refusals/timeouts/invalid deliverables score 0.

## Failure modes (share of runs affected)
Only **2.2%** of runs fail outright (execution/timeout/refusal) — most points are lost to **defects in videos that do render**: signal/collateral degradation (P02, P03) 75.8%; temporal boundary & replay errors (P01, P05, P08) 65.4%; programmatic layout/timing drift (P04, P09) 56.9%; narrative omission & factual drift (P05, P08, P09) 52.9%; audio-visual/beat desync (P01, P06, P07) 43.3%.

## Cost–quality Pareto
Spending more does not buy a better edit: **Gemini 4 Neon scores within 1 point of GPT-6.3-astra at ~half the API cost — $5.43 vs $10.34 per task**. Pareto frontier runs from DeepSeek-v4.1-Flash ($0.52) through Qwen4-Max, GPT-6.2-sol, Claude Opus 5.5 to Gemini 4 Neon and GPT-6.3-astra.

## Relevance to Our Domain
- Agentic-LLM capability assessment: an example of **tiered ground-truth determinacy** (L1→L3) as an eval-design pattern reusable for any tool-using agent benchmark (compare the KB's FrontierCut-unrelated agent-eval notes).
- Cautionary data point for claims of "video-ready" agents: universal sub-60/100 scores.

## Verification
- Metadata + abstract verified via arXiv API 2026-12-20. Leaderboard, per-category scores, failure-mode table and cost data extracted from the official project page 2026-12-20 (leaderboard itself verified 2026-12-18). 23 authors, first author Qingle Liu; 26 pages, 9 figures, 7 tables; cs.AI. An earlier enricher draft reframed this paper as an "information bottleneck" benchmark with "300 tasks" — fabricated; the paper is a video-editing benchmark with 225 tasks (see run report of 2026-12-20).

## References
- Paper: https://arxiv.org/abs/2612.29424
- Project page + leaderboard: https://lab.einsia.ai/frontiercutbench

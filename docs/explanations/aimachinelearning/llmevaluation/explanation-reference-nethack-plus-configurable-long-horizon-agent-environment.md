---
title: 'NetHack+: A Configurable Environment for Long-Horizon Agent Research'
diataxis: Explanation
domain: ai-machine-learning
topic: llm-evaluation
source: 'arXiv: NetHack+: A Configurable Environment for Long-Horizon Agent Research
  (arXiv:2612.06161)'
source_url: https://arxiv.org/abs/2612.06161
date: 2026-12-06
keywords:
- knowledge-base
- llm-evaluation
- ai-machine-learning
- explanations
---
# NetHack+: A Configurable Environment for Long-Horizon Agent Research

**Authors:** Jonathan Liu (Princeton, Prime Intellect Residency), Alex L. Zhang, Seth Karten (Princeton University / Prime Intellect / MIT). arXiv:2612.06161, submitted 2026-12-03, cs.CL, 23 pages. Code: https://github.com/liujonathan24/NetHack-hub

> Editor's note (2026-12-06): this note was rewritten after a zookeeper audit found its earlier "21 configuration categories / 8 evaluation axes / 56 parameters / >1M configurations" summary did not appear anywhere in the paper. The content below is grounded in the verified v1 abstract and full text.

## Overview
NetHack remains unsolved by benchmark agents (only 1.8% of 46.8k human games in the NetHack Learning Dataset end in an ascension; no benchmark agent has solved it without human help). The paper argues a large share of that difficulty is *infrastructure*: the NetHack Learning Environment (NLE) runs one game per process (game state lives in hundreds of global variables), so it cannot support checkpointing or checkpoint-based search, and its vi-style toggle menus waste LLM token context. NetHack+ is a refactored, configurable engine that fixes this.

## Key Contributions
- **NetHack+ engine**: refactoring of NLE's 100k+ lines gathers mutable state into a single per-environment struct → thousands of games per process, **2.1× NLE throughput at 64 games/thread**, **O(1) save/restore/branch** (20×+ faster checkpointing than NLE), live-editable gameplay constants (fog-of-war toggle, health regen, map generation). **17 difficulty settings** (6 generation + 11 live knobs); 12 observation formats; action surfaces: vi, NetPlay, NetCore, code. Integrates with PufferLib, Gym, and Prime Intellect Verifiers.
- **BAL_min metric**: the *lower* of BALROG's two human-derived ascension-probability scores (dungeon depth Dlvl, experience XL). Unlike BAL_max, it punishes reward hacking — descending fast without gaining experience. Striking finding: **4 of 5 interventions that raise BAL_min decrease BAL_max**, i.e. metric choice changes the verdict on agent progress.
- **Prime-Agent-Explore (PAE)**: a Go-Explore-style orchestrator algorithm — checkpoints saved every 20 LLM calls and at every Dlvl/XL change; an orchestrator selects which checkpoint to resume and issues directives to rollout agents. With GLM-5.2 and 30 attempts (full vision): **11.38% BAL_min, 34.7% BAL_max** (8.6× / 3.5× single-life baseline; beats best-of-k independent lives by 1.6–2.8× at equal attempts). With fog-of-war: **6.03% BAL_min vs 4.03%** for the strongest BALROG single-life entry (GPT-6 Astra). Transfers to MiniHack, Crafter, TextWorld (~71% average score increase; highest reported TextWorld score).
- **Harness findings**: interface improvements + continual-harness optimization (orchestrator edits agent memories/skills between games) give ~1.5× baseline BAL_min. NetCore skill set compresses up to 50 vi actions into one LLM turn. Claude Code edges out Prime Agent on metrics but uses **2.7× the uncached input tokens**.

## Relevance to Our Domain
Reference for agent-evaluation infrastructure in this KB: (1) checkpoint/restore + an orchestrator is a cheap, general lever for long-horizon agents — directly reusable in our own agent test harnesses; (2) the BAL_min vs BAL_max divergence is a cautionary example for any progression metric we design — check whether agents can game it by sacrificing a dimension; (3) the "17 knobs" configurability (vision, regen, map gen) is a practical checklist of what to hold constant vs vary when ablating perception/control vs planning.

## References
- Paper: https://arxiv.org/abs/2612.06161
- Code: https://github.com/liujonathan24/NetHack-hub
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.06161
- Background: BALROG leaderboard, NLE (Küttler et al. 2020), MiniHack (Samvelyan et al. 2021), Go-Explore (Ecoffet et al. 2021)

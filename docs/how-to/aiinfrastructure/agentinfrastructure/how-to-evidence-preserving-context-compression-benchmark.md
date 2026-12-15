---
title: Benchmarking Context Compression for Long Agent Runs Without Losing Evidence
  (How-to)
diataxis: How-to Guide
domain: ai-infrastructure
topic: agent-infrastructure
source: 'arXiv: Testing Context Compression for Long AI Agent Runs with Evidence-Preserving
  Benchmarks (arXiv:2612.22551)'
source_url: https://arxiv.org/abs/2612.22551
date: '2026-12-15'
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- how-to
---
# How to Test Context Compression for Long Agent Runs

*Md Tanvir Ala, Sadman Huq, Md Rizwan Parvej, Syed Rifat Raiyan. arXiv:2612.22551 (cs.CR; cs.AI), submitted 2026-12-14.*

## Goal
Set up an evaluation that tells you whether a context-compressor (truncation, sliding window, semantic selection, summarization, sub-agent memory) keeps an agent able to **do the next task** — not just reproduce text — over runs of hundreds of turns. Use it before you ship a compressor into production agents, or to compare compressor vendors honestly.

## Why This Procedure Exists
Compressors are usually tuned on long-context QA benchmarks (LongBench, NoCha, ∞Bench), which reward *surface recall*: if the compressor can quote back a passage, it passes. Agents do not quote — they continue acting: calling the right tool with the right argument, honoring constraints that were stated 200 turns ago, keeping consistency between artifacts. Evidence can stay present in a summary yet become unusable for action. That failure is invisible to QA-style tests, and existing compression studies don't even report it consistently (they disagree on which compressors are strongest).

## Steps
1. **Generate long agentic traces** with an LLM-assisted trace generator seeded by your own task distribution, then manually validate each case so the traces resemble real runs (hundreds of turns, 1K–85K tokens).
2. **Define evidence units**: for each upcoming probe, mark the *minimal* spans in the history that must survive compression for the probe to be answerable/actable (e.g., a config value, a failed-attempt fact, a user constraint).
3. **Apply each candidate compressor** — naive baselines first (truncation, sliding window), then semantic selection and recursive summarization, then any sub-agent-memory design you are evaluating.
4. **Run four outcome families** against the compressed context:
   - *Faithful continuation*: does the agent's next action match the one the uncompressed agent would take?
   - *Usable evidence retention*: can the agent still use marked evidence spans for the next action (not just recite them)?
   - *Consistency*: do cross-turn constraints and artifacts stay coherent?
   - *Robustness*: does it hold under adversarial distractors and tool-noise injection?
5. **Score the failure modes**, not just accuracy: report which evidence units were dropped vs. present-but-unusable, and per-position degradation across the run.
6. **Compare against token-budget curves**, not single numbers: compressors diverge sharply as budgets tighten; a design that wins at 50% budget can be worst at 10%.

## Verification
The paper's released artifacts (cases, gold sets, prompts, scoring code) give you a reference run: reproduce their finding that the strongest compressors *vary by outcome family* — a method leading surface recall can trail on usable evidence. If your compressor passes surface recall but fails step 4's evidence-usability probes, you have reproduced the paper's core diagnostic and should reject it for agentic use.

## Expected Outcome
A per-compressor profile across the four outcome families plus failure-mode histograms — enough evidence to choose, tune, or reject a compression strategy for production agents.

## References
- Paper: https://arxiv.org/abs/2612.22551
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.22551 (not yet indexed at time of writing — paper is &lt;24h old)
- Related KB notes: context-health instrumentation (CAFeS-AX), trace-aligned diagnostics for agentic pipelines

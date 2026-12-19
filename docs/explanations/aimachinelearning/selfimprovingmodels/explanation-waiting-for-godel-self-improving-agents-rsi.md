---
title: 'Waiting for Gödel: Do Self-Improving Agents Improve at Improving?'
diataxis: Explanation
domain: ai-machine-learning
topic: self-improving-models
source: 'arXiv: Waiting for Gödel: Do Self-Improving Agents Improve at Improving?
  (arXiv:2612.06167)'
source_url: https://arxiv.org/abs/2612.06167
date: 2026-12-05
keywords:
- knowledge-base
- self-improving-models
- ai-machine-learning
- explanations
---
# Waiting for Gödel: Do Self-Improving Agents Improve at Improving?

## Overview
This paper tackles a measurement problem at the heart of recursive self-improvement (RSI): *how do you actually tell whether a system is getting better at producing further improvements?* The authors argue that the common approach — watching for accelerating benchmark performance — can mislead, because benchmark gains do not isolate the specific capability of "improving the improver." They introduce a clean evaluation method built on distinguishing two roles an agent plays in self-modification (the **editor** that makes a change and the **target** being changed), and apply it to the self-modification of agent harnesses across five models and three benchmarks. The headline finding is sobering: self-modification improves task performance, but the evolved "editors" do *not* reliably produce better edits than the original ones.

## Problem Statement
RSI is a feedback loop in which improvements to a system also make it better at producing further improvements. As AI models increasingly contribute to the research and engineering of their successors, measuring the strength of that feedback becomes important. But detecting RSI by looking for accelerating benchmark scores conflates two different things: (1) the system doing better on tasks, and (2) the system becoming better at *generating* improvements. Benchmark improvement does not necessarily isolate a change in the ability to produce further improvements — so a naive "the curve is steepening" signal can be misleading.

## Key Contribution
- A **role-based evaluation method**: distinguish the **editor** (the agent making a modification) from the **target** (the thing being modified). By comparing the *initial* and *self-modified* agents in their role as editors of the *same* set of targets, you can quantify a model's actual capability to recursively self-improve — decoupling "improving ability" from raw task performance.
- **Empirical application** to self-modification of agent harnesses across **five models and three benchmarks**.
- A **re-analysis of apparently conflicting prior evidence**, showing that a simple prompt change substantially narrows the previously reported advantage of evolved editors — i.e., part of the earlier signal was an artifact of how the comparison was framed.

## Technical Approach
The methodology is comparative and controlled: hold the targets fixed, and let both the original agent and its self-modified version act as editors on those same targets. The difference in edit quality (not just downstream task score) is the measured RSI signal. This design directly answers "is the improved system a better *improver*?" rather than "does the improved system do better?" — which is exactly the quantity that matters for compounding self-improvement loops.

## Results
- **Self-modification improves validation task performance across all five models** — the loop does produce working improvements on the tasks themselves.
- However, **evolved editors do not consistently produce better edits than their initial counterparts**, even when there is explicit selection for editor advantage. The "improving at improving" signal is weak or absent in this setup.
- One consistent positive: evolved editors **generate fewer tokens per edit** — a genuine efficiency gain in the editing process, if not a quality gain.
- Re-examining prior work's conflicting claims, the authors find that **a simple prompt change substantially narrows the reported advantage of evolved editors**, suggesting some earlier RSI-positive results were sensitive to framing rather than robust capability differences.

## Relevance to Our Domain
This is a methodology note for the KB's **self-improving models / RSI** thread (which already covers experience-handoff RL, RSI-Prime "train models to train models," and evidence-guided infra optimization). Its contribution is *how to measure* RSI rather than a new improvement technique — useful for interpreting any claim that an agent or harness is "recursively self-improving." The negative-leaning result (task gains without editor-quality gains, and prompt-sensitivity of prior positive findings) is a useful calibration against over-optimistic RSI narratives.

## References
- Paper: https://arxiv.org/abs/2612.06167 (v1, submitted 2026-12-03; primary cs.AI)
- Authors: Anja Surina, Thomas Foster, Louis Kirsch, Edward Hughes
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.06167

## Status (verified 2026-12-05)
Title and abstract verified against the arXiv API metadata fetched 2026-12-05. Content derived from the published abstract; no new empirical claims introduced beyond what the paper states.

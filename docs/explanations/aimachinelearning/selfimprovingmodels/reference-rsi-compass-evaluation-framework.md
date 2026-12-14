---
title: RSI-Compass — A Two-Axis Framework for Evaluating Recursive Self-Improvement
diataxis: Explanation
domain: ai-machine-learning
topic: self-improving-models
source: arXiv
source_url: https://arxiv.org/abs/2612.18769
date: 2026-12-14
keywords:
- knowledge-base
- self-improving-models
- ai-machine-learning
- explanations
---
# RSI-Compass: Evaluation Framework for Autonomous and Recursive Self-Improvement

## Overview

RSI-Compass (Hypervolve AI) is an extensible framework for measuring what AI systems actually achieve when they try to improve research artifacts — and themselves. Its core move is disambiguation: most "self-improvement" claims conflate *what* is being improved, *how far* the improvement moves from the original, and *who* made the improvement. RSI-Compass separates these with a two-axis taxonomy plus a difference-in-differences metric, then runs 10 tasks across 5 scientific domains against open agent systems.

## Taxonomy Specification

**Axis 1 — transition distance**: how far the produced artifact moves from its starting point (small patch → substantially new method).

**Axis 2 — recursion order**:

| Tier | Loop ownership | Meaning |
|------|---------------|---------|
| Tier 0 | External human/orchestrator | Autonomous *research* on artifacts |
| Tier 1 | System improves an improvement-process component once | One-round self-improvement |
| Tier 2 | System improves the improver, iteratively | True recursive self-improvement (RSI) |

**Metric — Δ_RSI**: a difference-in-differences score. Improvements are compared against a controlled arm (same artifact, same time budget, no-improvement control), neutralizing base-artifact quality and model-capability confounds.

**Task suite**: 10 tasks spanning 5 domains (mathematics, physics, machine learning, chemistry, biology), each with a starting artifact, verifier, and scoring rubric; loop components (proposer, verifier, memory) are pluggable.

## Formal Protocol (v0.1)

**Research system R vs. target system T.** Each task τ defines an initial target state T_init, allowed modification scope, compute/wall-clock budget B, and an independent evaluator. The **target system T** is the per-task deliverable (post-trained checkpoint, predictor, agent harness) and is reset every task; the **research system R = (M_R, H_R, ℳ_R)** — foundation models, harness/control logic, persistent memory/skills — persists across tasks and is the sole subject of self-improvement. Conflating the two is the common measurement error in SI claims (training a stronger math model improves a deliverable, not the researcher).

**Dual loops.** Inner loop: T = Research(R, τ; B) with R frozen. Outer loop: R′ = Evolve(R, D, E; B_evo) over an evolution arena D with permitted experience E — algorithm-agnostic (memory/skill distillation, harness rewrite, own-weights post-training, or all three).

**Frozen snapshot discipline.** Every R₀, R₁, R₂… is serialized immutable before evaluation; no hidden state across runs — makes score changes causally attributable to explicit updates.

**Δ_RSI (difference-in-differences).** Two-branch controlled protocol over sequential arenas (D₁, D₂) and held-out T_eval leak-free w.r.t. both: treatment branch R₁ (evolved on D₁) and control branch R₀ both run identical loops on D₂; Δ_RSI = [P(R₂⁽¹⁾) − P(R₁)] − [P(R₂⁽⁰⁾) − P(R₀)]. This cancels the standalone D₂→T_eval learning effect. On bounded metrics, headroom-normalized Δ̃ is used; monotonic progression P(R₂⁽¹⁾) > P(R₁) > P(R₀) tracks sustained multi-round growth (position/velocity/acceleration analogy).

**Transfer pairs.** Each family pairs a Base task S₁ with a coupled Near task S₂ (same research paradigm, shifted difficulty/scale/mechanism — e.g. PostTrain-GradeMath → competition-level PostTrain-CompMath; Protein-Stability → sequence-disjoint Protein-Binding), giving Δ_self (in-task) and Δ_near (near-transfer).

**Integrity pillars:** information/test-data isolation (hidden-test vs public-test regimes + independent post-run policy audits), budget parity + stochasticity controls (matched no-evolution controls, repeated trials), transparent failure semantics (failed/partial/unaudited runs never dropped from the denominator; native-metric-first reporting).

## Key Empirical Findings

- **Scope**: v0.1 = 10 long-horizon tasks in 5 coupled families (model post-training, multimodal training recipes, agent harness engineering, AI-for-science), containerized verification, independent policy auditing, live leaderboard. Evaluated 6 frontier research systems × 3 self-evolution paradigms.
- **No dominant system**: leaderboard rankings reshuffle across tasks, domains, and tiers — per-task rankings do not predict per-domain behavior.
- **External-loop self-improvement (Tier 0) is reliable**: positive in-domain gains on 10/10 tasks, positive near-transfer on 13/15 task–baseline pairs, positive on held-out OOD tasks — improvements are not mere overfitting to the verifier.
- **Naive one-round evolution is fragile (Near-Transfer Paradox)**: gains amplify on Protein Modeling (**+32%**) and LLM Post-Training (**+22%**), attenuate for harness engineering, and evolving on the 40k Mixed40K pool produced *negative* transfer (−5% and −10% on two baselines) when aggressive updates overfit the pool; gains are pool- and model-specific.
- **Evolution closes the capability gap**: mid-tier agents after self-evolution rival or surpass stronger static frontier systems on the same tasks.

## Relevance to Our Domain

The reference table to consult before accepting any self-improving-agent claim: ask *which tier*, *what control arm*, *what Δ vs. control* — a Tier-0 gain is not an RSI claim. The negative-transfer results are a caution for anyone running evolutionary loops over shared pools; the Tier-0 reliability results support shipping external-loop improvement (proposal→verify→adopt) in agentic pipelines today.

## References

- Paper: https://arxiv.org/abs/2612.18769
- HTML full text: https://arxiv.org/html/2612.18769
- Code: https://github.com/hypervolve-ai/rsi-compass
- Leaderboard: https://hypervolve-ai.github.io/rsi-compass/
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.18769

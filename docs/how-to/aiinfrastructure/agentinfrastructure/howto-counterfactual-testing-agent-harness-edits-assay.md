---
title: How to Validate Agent Harness Edits with Counterfactual Paired Runs (ASSAY)
diataxis: How-to Guide
domain: ai-infrastructure
topic: agent-infrastructure
source: arXiv
source_url: https://arxiv.org/abs/2612.17171
date: 2026-12-14
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- how-to
---
# How to Validate Agent Harness Edits with Counterfactual Paired Runs (ASSAY)

## Overview
Automatic "harness evolution" improves LLM agents by editing everything *around* a frozen model — prompts, tools, memory, control flow — guided by failed trajectories. The failure mode of naive harness evolution is that episode outcomes are a terrible feedback signal: a failure doesn't say *where* the run went wrong, and a pass after an edit doesn't prove the edit did anything (the rerun might have succeeded anyway, or never reached the code path the edit changed). ASSAY turns each candidate edit into an explicit hypothesis — "if the harness intervenes at *this* execution state, the run will do better" — and tests it with paired counterfactual rollouts from a shared state. Use this procedure whenever you iterate on agent scaffolding and cannot afford edits that look good on paper but do nothing in production.

## When to Use This
- You run an automated or human-in-the-loop loop that edits agent prompts/tools/memory based on failure traces.
- You observe edits "passing" validation yet not moving test scores, or regressions that appear randomly.
- You want a statistically disciplined accept/reject rule for harness changes instead of vibes.

## Procedure
1. **Collect trajectories** for your agent on a task suite (ASSAY uses WebShop, ScienceWorld, AppWorld, GAIA2 with mid-size open models such as Qwen3.8-27B and DeepSeek V4.1-Flash).
2. **Organize runs into a prefix tree** of execution states. Walk the tree to find *divergence states* — states after which some continuations succeed and others fail. These are the only places where an edit plausibly matters.
3. **Attach each candidate edit to a hypothesized divergence state.** An edit with no claimed intervention point is not testable — reject or refine the proposal first.
4. **Branch and run paired counterfactuals**: from the same saved state, roll the agent forward twice — once with the original harness, once with the edit — and compare outcomes. Pairing from an identical state eliminates the "it would have passed anyway" confound.
5. **Confirm on held-out states with a sequential test**: repeat the paired runs on states that were *not* used to generate the edit proposal. Accept the edit only if the paired improvement persists; a sequential test lets you stop early when evidence is conclusive in either direction.
6. **Ship only edits that survive step 5**, keeping per-edit provenance (hypothesized state, paired-run statistics) so regressions can be attributed later.

## Why It Works
Two biases kill naive harness evolution: outcome attribution (end-of-episode signals can't localize failure) and placebo passes (a pass where the edit never activated). The prefix tree fixes localization by construction; paired branching from identical states fixes the placebo problem; held-out states plus a sequential test fix overfitting of edits to the trajectories that inspired them. ASSAY reports the highest test scores among harness-evolution baselines across all four benchmarks.

## Pitfalls
- Editing against aggregate failure statistics instead of specific states → the edit activates on almost no rollouts and validation is noise.
- Rerunning whole episodes instead of branching from the divergence state → irreproducible variance and inflated "improvements".
- Validating on the same states used to propose the edit → guaranteed optimistic bias.

## References
- Paper: https://arxiv.org/abs/2612.17171 (arXiv:2612.17171, cs.LG/cs.AI/cs.CL, submitted 2026-12-10)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.17171
- Related in KB: how-to/aimachinelearning/agentarchitecture (trace comparison diagnostics, drift monitoring for cheap agent escalation)

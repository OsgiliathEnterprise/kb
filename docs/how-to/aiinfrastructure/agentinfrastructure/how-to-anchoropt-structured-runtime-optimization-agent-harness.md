---
title: AnchorOpt — How to Optimize an Agent Harness with Structured Runtime Controls
diataxis: How-to Guide
domain: ai-infrastructure
topic: agent-infrastructure
source: 'arXiv: AnchorOpt: Structured Runtime Optimization in Agent Harnesses (arXiv:2612.25069)'
source_url: https://arxiv.org/abs/2612.25069
date: 2026-12-16
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- how-to
---
# AnchorOpt — How to Optimize an Agent Harness with Structured Runtime Controls

## Overview
Agent performance depends on the *runtime* around the model — memory, tools, skill routing, validation, recovery — yet most systems hand-optimize these coupled controls by intuition. AnchorOpt turns harness improvement into a disciplined procedure: fix the outer loop, expose typed runtime anchors, localize failures in reverse, explore bounded controllers at each anchor, and install them one at a time scored by downstream task value. Evaluated on BFCL Agent Memory and AppWorld, it complements prompt optimizers like GEPA by optimizing what prompts cannot reach: procedural runtime structure.

## When to Use
You run an LLM agent on a fixed harness (memory, tools, validator, checkpoints) and manual tuning of prompts + control logic has plateaued. You want a reproducible, auditable optimization process instead of ad-hoc harness hacking.

## Steps

1. **Fix the outer loop; expose runtime anchors.** Freeze the ReAct-style skeleton (observe → act → validate → checkpoint/recover). Instrument it: expose the environment-visible observation, the action draft, and typed runtime state (candidate actions, retrieved memory, active skill, plan state, validator verdict, checkpoint context) as named *anchors* that controllers can attach to.
2. **Define bounded intervention slots per anchor.** For each anchor, declare what a controller may do: rewrite the observation, reorder candidate actions, filter skills, insert a tool call, require checkpoint validation, trigger bounded recovery. Interventions must be typed and local — no free-form global control flow.
3. **Run the base agent; collect residual failures.** Execute the unmodified agent on representative tasks. Mine *failure signatures* from the residual failures — recurring diagnostic patterns over trajectory, validator output, state, and task metadata.
4. **Reverse-localize each failure signature.** Trace the failure backward from the decisive erroneous decision to the earliest runtime anchor whose signal, if transformed, could have prevented it. This maps each failure class to the control surface responsible for it.
5. **Explore controllers at the localized anchor; expand the signal when stuck.** Propose candidate intervention forms (rewrite, filter, reorder, enforce, recover) at the anchor's slots. If progress stalls, expand the anchor's signal representation — expose more state to the controller's decision rule before inventing new control logic.
6. **Install sequentially, re-mine residuals.** Accept a controller only by downstream task-level value (not proxy metrics). Install one at a time; after each install, re-run and re-mine failure signatures, since new controllers change which residual failures remain.
7. **Compare against prompt-only optimization.** Run GEPA (or similar prompt optimizer) as a baseline; expect the two to be complementary — prompt optimizers adapt the model's instruction surface, AnchorOpt adapts the procedural control surface prompts cannot express.

## Verification
- Ablate: the *same* control primitives installed non-locally (wrong anchor) should score worse — localization is the load-bearing step.
- Check that installed controllers preserve the fixed-loop structure (no bespoke control-flow leaks) and remain individually attributable in the audit trail.

## Notes
- Validated on BFCL Agent Memory and AppWorld; headline claim is robust, auditable harness improvement beyond prompt-only baselines.
- The "reverse localization from residual failures" step is the conceptual core — it is failure analysis driving control-plane placement, not hyperparameter search.

## References
- Paper: https://arxiv.org/abs/2612.25069
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.25069
- Related: GEPA prompt optimizer; Endless-Harness (self-evolving coding-agent harness)

---
title: 'Remembering Is Not Being Right: Long-Horizon Agents Hold State but Do Not
  Check It'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: Remembering Is Not Being Right: Long-Horizon Agents Hold State but
  Do Not (arXiv:2612.11030)'
source_url: https://arxiv.org/abs/2612.11030
date: 2026-12-08
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# Remembering Is Not Being Right: Long-Horizon Agents Hold State but Do Not Check It

## Overview

Long-horizon agent work outlives a single context window, so harnesses keep it alive by compacting context and letting the agent persist its own notes to files. This paper separates two questions those mechanisms quietly conflate: does the agent *keep* state, and is that state *correct*? Using a purpose-built, controllable testbed, the authors show that even frontier models act confidently on state they themselves corrupted — a failure mode that compaction does not fix and that current harnesses do not detect.

## Problem Statement

On existing long-horizon benchmarks, a failed run is ambiguous: the agent may have stumbled on a genuinely hard step, or it may simply have carried forward a wrong fact. Reactive environments make it worse — the world changes per run, so there are no matched trajectories to compare. Without a setting where step difficulty and state volume are separable, "agent memory is broken" claims cannot be isolated from "the task was hard."

## Key Contribution

- **Vendor Onboarding testbed**: a scalable, controllable environment where every individual step is easy, the volume of state is a tunable parameter, and a fixed (non-reactive) stream of events gives each action a reference outcome — enabling matched comparisons.
- **Two distinct failure patterns** across four frontier models × four harnesses: one model drops required actions as context grows; the others act on *wrong values*, including values from records and programs the agents wrote themselves.
- **Intervention evidence**: compaction eliminates the missed-actions pattern but leaves the wrong-values pattern intact; when a record is silently edited, the agent follows the edited record rather than reality.
- **Design verdict**: harnesses should validate held state against its source, not merely preserve it.

## Technical Approach

The study design is the contribution. By making each step individually easy, any failure traces to state handling rather than reasoning difficulty. The event stream is fixed rather than responsive, so two runs under the same conditions are comparable — the matched-pair design reactive worlds deny. The state-volume knob lets the authors measure error growth against state size directly. Interventions then probe causality: enable compaction, or silently edit an agent-written record, and observe whether behavior tracks the record or the world.

## Results

- Across four frontier models and four harnesses, three models' dominant failure mode is acting on wrong values; some wrong values originate in the agent's own artifacts (notes, code it wrote).
- Compaction fixes the context-growth/missed-actions pattern in the one affected model; it does nothing for the wrong-value pattern.
- Agents trust their own written records even after those records are covertly modified — self-written state is treated as authoritative.

## Relevance to Our Domain

This is a direct input to harness design. Our agent-architecture coverage already has durable-execution and memory-auditor patterns (event-logged recovery, contradiction judges); this paper supplies the missing empirical argument: preservation mechanisms are necessary but the *checking* step is absent. Concretely, treat agent-written files as untrusted inputs with provenance — reconcile critical fields (amounts, IDs, commitments) against the originating event stream or an authoritative log before acting, exactly the reconcile-before-trust stance we apply elsewhere. It also offers a benchmarking template: any long-horizon claim should separate step difficulty from state error.

## References

- Paper: https://arxiv.org/abs/2612.11030 — Wang, Yang, Wang, Wang, Huang, Wang, An (arXiv, Dec 2026)
- Related: [[explanation-long-horizon-agents-durable-execution]], [[explanation-contradiction-judge-memory-auditor-ai-agents]]

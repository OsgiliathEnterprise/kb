---
title: 'Agent Control as Code: A Declarative Specification for Cross-Plane Agent Governance'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: Agent Control as Code: A Declarative Specification for Cross-Plane
  Agent Governance (arXiv:2612.03493)'
source_url: https://arxiv.org/abs/2612.03493
date: 2026-12-03
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# Agent Control as Code: A Declarative Specification for Cross-Plane Agent Governance

## Overview
Agent Control as Code (ACaC) is an **implementation-independent declarative contract** for governing autonomous AI systems across their control planes. It standardizes governance over four primitives, **N = (H, M, T, O)**: hard policies, mandates, defeasible tenets, and post-action obligations. The target problem is *normative fragmentation* — the practical reality that operational rules for an agent are scattered across its reasoning harness, authorization gateways, coordination services, and execution targets, so no single artifact defines what the system may do. ACaC provides one contract all planes must satisfy, together with formal properties and a reference implementation (openkedge/kedgespec).

## Problem Statement
When governance rules live in many places, cross-plane alignment breaks in two mirror-image ways:
- **Authority drift** — an action that no plane authorized gets admitted because each plane's local view looks fine.
- **Discretion loss** — a properly delegated action gets blocked because some plane's local rule does not see the delegation context.

Both are symptoms of there being no single, checkable specification binding the planes together.

## Key Contribution (specification surface)
- **Four-primitive contract N = (H, M, T, O)**: hard policies (non-negotiable constraints), mandates (delegated permissions), defeasible tenets (default rules that can be overridden under stated conditions), and post-action obligations (duties triggered after an action).
- **Unified semantics**: partial-observability correctness, compositional coverage across planes, and scoped reasoning reuse, with AST-derived contrastive refusals (refusals explain *which* rule blocked the action and why it could not be overridden).
- **Proved properties** (under stated assumptions): commitment-boundary coverage, draining safety, unified mode-indexed global safety, and conditional behavioral autonomy-loss reduction under preflight envelopes.

## Technical Approach / Verification Artifacts
The specification is verified against independent oracles rather than asserted:
- **Native Cedar policy evaluation** matches the reference semantics across **6,144 bounded states**, catching 5/5 injected defects; per-policy corroboration via Z3 SMT.
- **Python + TLA+/TLC model checking** verify revocation, split-store recovery, draining, and global composition with **zero violations** over 11,114 distinct TLC states; mutation testing catches 9/9 Python and 5/5 TLC mutants.
- **Four-process loopback execution** records zero safety violations end-to-end.

## Results (live LLM study)
Replayed from retained logs, prose-only governance rules triggered unnecessary escalations (**19/25 on GPT-5.6; 6/25 on claude-fable-5**). Structured preflight under the ACaC contract eliminated them (**0/25**), and cumulative feedback reached **60/60 authorized resolutions versus 11/60** for the baseline (10/59 excluding one outlier) — evidence that a machine-checkable contract measurably reduces both false blocks and missed authorizations in live agent loops.

## Relevance to Our Domain
A reference-grade specification for the KB's **agent architecture / governance** topic. It gives teams a concrete vocabulary (H/M/T/O) and a verification recipe (Cedar + SMT + TLA+/TLC + mutation testing) for the question "who is allowed to do what, across all the planes an agent touches?" — complementary to runtime monitors and sandboxing notes in the KB.

## References
- Paper: https://arxiv.org/abs/2612.03493
- Reference implementation & verification artifacts: https://github.com/openkedge/kedgespec
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.03493

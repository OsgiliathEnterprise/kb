---
title: 'Nothing Is Harder Than Nothing, Until You Write It Down: Absence Conventions
  in Stateful Tool Use'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: 'arXiv: Nothing Is Harder Than Nothing, Until You Write It Down: Absence Conventions
  (arXiv:2611.41768)'
source_url: https://arxiv.org/abs/2611.41768
date: 2026-12-01
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# Nothing Is Harder Than Nothing, Until You Write It Down: Absence Conventions in Stateful Tool Use

## Overview
When a tool updates a record, *leaving a field out* can either keep it unchanged or reset it to a default — and models routinely get this wrong. This paper introduces **LeaveItOutBench**, a benchmark for how large language models handle omitted fields, empty/falsy values, explicit `null`, and values that match the default in **stateful function calling**. Its central finding: LLMs are highly accurate when omission means "no change" but collapse to near-zero accuracy when omission means "reset to default," and writing the rule down fixes most of the gap.

## Problem Statement
Stateful tools (the kind agents call repeatedly to mutate records) have an under-specified corner: what does *absence* mean? Two equally common conventions exist — omission keeps the field unchanged, or omission resets it. Tool descriptions frequently leave this unstated. The paper asks how reliably models apply each convention, and whether documenting the rule closes the gap.

## Benchmark Design (LeaveItOutBench)
- **Task pairs:** each pair changes exactly *one* update rule for the same request, schema, and target state — isolating the effect of the absence/empty/null/default convention.
- **Model output:** one JSON tool call, written as text.
- **Scoring:** the full resulting state is scored after the call, **distinguishing stored values from inherited defaults** (so a model that "gets it right" by accident of defaulting is not credited).
- **Controlled prompt:** when the tool description leaves the rule unstated, both tasks in a pair use the identical prompt.

## Key Results

| Condition | Exact accuracy |
|---|---|
| Conventional rules (5 pre-registered models, 120 held-out task families) | **76.2%** |
| Reversed rules (same setup) | **49.5%** |
| Gap | **26.7 points** |
| Omission keeps field unchanged (32 omission families) | **76.9%** |
| Omission resets field to default (same 32 families) | **3.8%** |

- **Writing the rule down helps a lot:** defining the operations and adding a rule table raised accuracy under reversed rules by **39.8 pp** without worked examples, and **43.7 pp** with them.
- **Generalises to newer models:** three later models from two vendors also showed the gap under the short (unstated) description.
- **Limits of documentation alone:** in a follow-up on Qwen3-14B, two interfaces with explicit operations gained only **5.8 and 6.7 points** over full documentation — both **short of the pre-registered 8-point threshold**. So explicit operations help, but do not fully close the gap.

## Takeaways for Agent/Tool Design
1. **Never leave absence semantics implicit.** The single largest accuracy cliff (76.9% → 3.8%) comes from unstated reset-to-default conventions.
2. **Distinguish stored vs inherited defaults** in evaluation — otherwise default-matching answers mask real errors.
3. **Document the rule and show operations:** a rule table plus explicit operation definitions recovers most of the reversed-rule gap, with worked examples adding a further few points.
4. **Documentation has a ceiling:** even explicit-operation interfaces did not fully close the gap on the follow-up model, so runtime validation (schema checks, idempotency guarantees) remains necessary for stateful tools.

## Relevance to Our Domain
Stateful function calling is the backbone of tool-using agents, and this benchmark pinpoints a concrete, measurable failure mode — absence-convention confusion — that silently corrupts agent state. The practical guidance (state the rule, define operations, validate at runtime) maps directly onto harness and tool-design work already represented in the KB's agent-architecture notes.

## References
- Paper: https://arxiv.org/abs/2611.41768
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.41768

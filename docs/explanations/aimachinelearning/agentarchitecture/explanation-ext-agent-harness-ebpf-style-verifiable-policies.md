---
title: 'ext: eBPF-Style Verifiable Policies for Self-Improving Agent Harnesses'
diataxis: Explanation
domain: ai-machine-learning
topic: agent-architecture
source: HackerNews
source_url: https://ut-infraai.github.io/2026/12/01/agent-harnesses-need-their-ebpf/
date: 2026-12-03
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- explanations
---
# ext: eBPF-Style Verifiable Policies for Self-Improving Agent Harnesses

The UT Austin InfraAI group (Ron Yifeng Wang, Aditya Akella) published [Agent Harnesses Need Their eBPF](https://ut-infraai.github.io/2026/12/01/agent-harnesses-need-their-ebpf/) (1 Dec 2026), presenting **ext**, a safe, extensible, self-improving agent harness. The core argument: when agents gain the ability to modify their own execution loop, the protection model should be borrowed from **eBPF** — not from exokernels.

## The problem: harnesses are systems too

Agent harnesses (Claude Code, Codex, etc.) span sandboxing, permissions, tool integrations, and execution loops — complex components that are costly to audit and maintain. Mainstream harnesses use **fixed heuristics chosen by developers**: preset compaction thresholds, generic summarization prompts, fixed reasoning effort. But agents have task-specific context that could make better execution decisions at runtime — and there is growing interest in self-evolving harnesses where agents modify the harness code itself.

## Why the exokernel model breaks down for harnesses

Recent work such as **Exo** applies the [exokernel](https://pdos.csail.mit.edu/6.828/2007/readings/engler95exokernel.pdf) idea: isolate low-level resources and let each application write its own resource-management policies, with the application bearing responsibility for correctness. In an agent harness that analogy fails: **a poorly written or buggy policy hurts the human operator, not just the agent** — it burns the operator's budget, violates project constraints, and fails the task the operator cares about. You cannot let unverified agent-written code run against your money and your safety rules.

## The ext design: narrow interface + proof before load

ext's key insight: give agents enough flexibility to improve their execution through an interface **narrow enough to verify every policy**.

- The **harness owns the mechanisms** and enforces invariants (sandboxing, accounting, safety rules).
- Agents write policies as **typed hooks in a restricted language** — the eBPF analogy: kernel provides safe primitives, programs are constrained.
- Before any policy or revision is loaded, an **SMT verifier (Z3) proves it satisfies the built-in and operator-specified rules for every valid hook input**.
- ext works with existing harnesses such as Claude Code **without modifying their source code**.

This is deliberately different from prompt-level "agent control": verification happens on formal policy artifacts, not on natural-language intent. It complements work like [Agent Control as Code](reference-agent-control-as-code-declarative-governance-spec.md) (declarative governance contracts corroborated with Z3/TLA+) and sits at the opposite end of the harness-design spectrum from [Freehand's Bitter-Lesson argument](explanation-freehand-bitter-lesson-agent-harnesses.md): ext keeps fixed mechanisms but lets the model choose *verified* policies over them.

## Evaluation results (early, code not yet released)

| Setting | Baseline | ext |
|---------|----------|-----|
| Safety audit | — | **0 rule violations across 550+ runs** |
| $0.30 budget, 1.2M-token incident-log QA (6 runs) | Exo overspent in 2/6 runs; all 7 of its spending guards failed correctness tests | Budget enforced in **6/6 runs**, answered every question in 5 |
| Compaction thrashing, 200K-window incident audit | Vanilla Sonnet 4.6 aborted both runs (**0/204**) | **199/204 and 204/204** |
| SWE-Marathon builds under 100K budget | — | +12 pp tests passed at **0.85× the run cost** |
| Multi-hop research QA, 100K budget | 33% full success | **53% at the same end-to-end cost** (0.92× excluding policy authoring) |
| Short coding tasks (DeepSWE, SWE-bench Pro, Terminal-Bench 2.1; Claude Code default 1M window) | Opus 14/27, Sonnet 15/27 | Reusable policy: Opus **22/27 at same cost**, Sonnet 18/27 at 1.19×, matched Haiku's solves at **0.40× the cost** |

The compaction-thrashing case is the headline failure mode being fixed: Claude Code ends a session when the context refills right after compaction three times in a row — under a 100K budget, vanilla Opus 5.5 building a Mastodon-style server stopped after 22 tool calls with **0/150 tests passing**, while ext ran 128 calls and passed **147/150**.

## Learning to write policies (RL)

Agents can analyze previous executions and develop reusable policies across runs. Going further, the team **trained Qwen3.5-9B to write safe and effective policies**:

- Using the verifier's acceptance decision as an RL reward raised valid policy generation from **12.5% to 97.8%**.
- Training on execution outcomes improved held-out research QA accuracy from **80.9% to 86.4%** at comparable cost.

The pattern — *constrained policy language + formal verifier as reward signal* — is a reusable recipe for making self-improvement safe: the improvement loop can explore freely, but only proofs gate what actually runs.

## Open questions

- ext is under active development; code release pending (waitlist at time of writing).
- Verification cost and hook coverage: how much of real harness behavior can be expressed in the typed-hook language?
- Operator rule authoring remains a human task — the verifier checks policies *against* rules, it does not invent the rules.

![ext architecture: verified policy loading](explanation-ext-agent-harness-ebpf-style-verifiable-policies.svg)

## References

- [Agent Harnesses Need Their eBPF — UT Austin InfraAI & LDOS Blog (1 Dec 2026)](https://ut-infraai.github.io/2026/12/01/agent-harnesses-need-their-ebpf/)
- [VERSE: Verified Self-Evolving Optimizer for Agent Harnesses (arXiv 2610.02616)](https://arxiv.org/pdf/2610.02616)
- [MOSS: Self-Evolution through Source-Level Rewriting in Autonomous Agent Systems (arXiv 2605.22794)](https://arxiv.org/pdf/2605.22794)
- [GEPA: Reflective Prompt Evolution Can Outperform Reinforcement Learning (arXiv 2507.19457)](https://arxiv.org/pdf/2507.19457)
- [Linux eBPF verifier documentation](https://www.kernel.org/doc/html/next/bpf/verifier.html)
- [Exokernel: An Operating System Architecture for Application-Level Resource Management (Engler et al., SOSP 1995)](https://pdos.csail.mit.edu/6.828/2007/readings/engler95exokernel.pdf)

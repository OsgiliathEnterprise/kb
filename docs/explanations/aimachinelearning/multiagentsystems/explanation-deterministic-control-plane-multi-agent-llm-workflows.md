---
title: Keeping AI Code Generation Honest — A Deterministic Control Plane for Multi-Agent
  LLM Workflows
diataxis: Explanation
domain: ai-machine-learning
topic: multi-agent-systems
source: DZone AI/ML
source_url: https://dzone.com/articles/deterministic-llm-code-generation
date: 2026-12-05
keywords:
- knowledge-base
- multi-agent-systems
- ai-machine-learning
- explanations
---
# Keeping AI Code Generation Honest — A Deterministic Control Plane for Multi-Agent LLM Workflows

A DZone case study (December 2026) from a team building data pipeline modules on a config-driven compute platform. Each module (cost forecast, volume estimate, revenue allocation) followed the same skeleton — load tables, apply joins, compute formulas, write outputs — with roughly **60% predictable boilerplate** eating 2–4 weeks of engineering time per module.

## The failure mode: procedural work delegated to a creative model

The classic agentic failure: the agent correctly handles all 10 steps of a task on Monday, then silently skips 3 of them on Tuesday for a nearly identical task. Nothing crashes; the output looks plausible; the gap surfaces in review — or production. LLMs are excellent at *creative* work (reading a spec, writing plausible code) and unreliable at *procedural* work (always running every check, never skipping a gate, stopping after N retries). Handing both to the same agent makes procedural guarantees only as good as the model's mood that day.

The fix: **move all the guarantees out of the agent and into deterministic code.**

## Architecture: control plane vs knowledge plane

Two deliberately separated layers:

- **Control plane** — a plain Python state machine. Owns *what runs next and whether it's allowed to proceed*. It advances tasks through a fixed sequence of gates, dispatches the right agent at each gate, counts retries, escalates to a human after a fixed budget, and persists state to disk so a run survives across sessions. Critically, it **never writes production code and never publishes anything**. It prints the next gated step plus a ready-to-dispatch prompt, records the result, and moves the marker.
- **Knowledge plane** — skill files (structured markdown) that teach agents *how* to do each step well: architecture patterns, validation checklists, edge cases to watch for.

> The control plane decides **what** runs and **whether** it passed. The skill files decide **how** it's done well. When the two disagree, the control plane wins.

Because gate order, retry budget, and escalation live in code — not in a prompt the model can reinterpret — agent behavior becomes predictable, auditable, and structurally unable to skip a step.

## The gate sequence

Every module moves through a fixed pipeline enforced by the state machine:

```
input → analyzed → user-confirmed → generated → validated → tested → dq-ready → cr-ready → done
```

An agent cannot jump from `generated` straight to `done`; it cannot reach `validated` without having produced something at `generated`. The gates are the contract, and the contract is executable.

The interesting gates:

1. **Grounding before planning (`input → analyzed`)**: the Analyzer agent takes the uploaded logic (spec, SQL script, spreadsheet of formulas) and produces a structured execution plan — every input table, transformation, null check, conditional branch. But *before* planning it grounds itself against reality: for every referenced table it makes a **read-only metadata call to the live data catalog** to pull real column names, types, and grain. It never invents a schema. Unknown column → emit `[SCHEMA MISMATCH]` and ask instead of guessing; unregistered table → emit `[NOT SUBSCRIBED]` and halt planning for that table. This makes a whole class of bugs visible at plan time.
2. **The one human gate (`analyzed → user-confirmed`)**: the execution plan is shown to a human before a single line of code is written. A misread requirement is cheapest to fix here, before generation, testing, and review compound on top. No amount of agent confidence advances past this line — only a person does.
3. **Generation, then adversarial review (`generated → validated`)**: the Code Writer agent generates the module from the *confirmed* plan. Then a **third, fresh Reviewer agent that did not write the code** checks the output against the Analyzer's plan through a fixed multi-point checklist — deny by default.

## The diagram

![Control plane vs knowledge plane with gate sequence](explanation-deterministic-control-plane-multi-agent-llm-workflows.svg)

```mermaid
flowchart TB
    subgraph CP [Control plane — deterministic Python state machine]
        G1[input] --> G2[analyzed] --> G3[user-confirmed] --> G4[generated]
        G4 --> G5[validated] --> G6[tested] --> G7[dq-ready] --> G8[cr-ready] --> G9[done]
    end
    subgraph KP [Knowledge plane — skill files (structured markdown)]
        S1[analyzer skills] --- S2[writer skills] --- S3[reviewer checklist]
    end
    A1[Analyzer agent] -.dispatched at.-> G2
    HUMAN[(Human gate)] -.confirms.-> G3
    A2[Code Writer agent] -.dispatched at.-> G4
    A3[Reviewer agent<br/>fresh, deny-by-default] -.dispatched at.-> G5
    CP -.retry budget / escalation in code.-> HUMAN
```

## Transferable takeaways for your own agentic workflows

1. **Separate orchestration from cognition.** Put sequencing, retries, and escalation in deterministic code; let the model do the creative work only.
2. **Make gates unskippable, not just documented.** A checklist in a prompt is a suggestion. A state machine is a contract.
3. **Never let an agent grade its own work.** Spawn a fresh reviewer with no stake in the output, and make it deny by default.
4. **Bound your retries in code.** "Try a few times then escalate" must be an integer comparison, not model discretion.
5. **Keep humans at the expensive-to-reverse boundaries** — confirming intent up front, and publishing to production at the end.
6. **Ground the model in real state before it plans.** Read the actual schema/environment; make the agent flag mismatches instead of inventing them.

> The agent accelerates. The control plane keeps it honest. Neither is optional.

## References
- [Keeping AI Code Generation Honest: A Deterministic Control Plane for Multi-Agent LLM Workflows (DZone)](https://dzone.com/articles/deterministic-llm-code-generation)
- [Runtime control plane for agentic AI (DZone, linked from the article)](https://dzone.com/articles/runtime-control-plane-for-agentic-ai)

---
title: PCBUnit — How to Give AI Hardware-Design Agents Unit Tests for Circuit Boards
diataxis: How-to Guide
domain: developer-tools-practices
topic: verification-evaluation
source: 'arXiv: Unit Tests for Circuit Boards: Closing the Feedback Loop for AI Hardware
  Design (arXiv:2612.27211)'
source_url: https://arxiv.org/abs/2612.27211
date: 2026-12-17
keywords:
- knowledge-base
- verification-evaluation
- developer-tools-practices
- how-to
---
# How to Build a Unit-Test Harness for AI-Generated Hardware Designs (PCBUnit)

## Goal

Let an AI agent design or edit a printed circuit board **and verify its own edits before fabrication** — catching datasheet-limit violations that design-rule checks (DRC) miss, so failures surface in minutes of simulation instead of weeks later on a built board. This note distills the method of **PCBUnit** (Huang, Ou, Chen, Wang, Zhao — MobiSys 2027 project) into a reproducible procedure.

## Why DRC Is Not Enough

DRC encodes only the *fabricator's geometry rules* (trace widths, clearances, drill spacing). It says nothing about **each part's electrical limits from its datasheet** — absolute maximum ratings, recommended operating conditions, thermal derating. An agent can produce a DRC-clean board that violates a component's datasheet and smoke on the bench. The feedback loop an agent needs is therefore: *per-part physical assertions with an oracle the agent cannot argue with*.

## Procedure

1. **Mine the oracle from documents that already exist.** The key observation: failure modes and their numeric limits are already written in datasheets and standards — you do not need to author test oracles from scratch.
2. **Give every part a cell per physics category.** Structure the test matrix as (component × physics domain: power, thermal, signal integrity, ESD, timing...) so coverage is auditable per category.
3. **Have the agent populate each cell**: enumerate failure modes and fill in the *quoted* limit, with a citation to the datasheet page. Quoted-with-citation limits are mechanically checkable against the source document — invented numbers are rejected.
4. **Run each check through a validated simulator, with an error band.** Every simulated reading carries a computed uncertainty band; verdicts pass/fail only against limit ± band. Anything simulation cannot decide safely is converted into a **bench step** (a physical measurement plan).
5. **Separate powers: the agent writes the tests, the harness grades them.** The agent authors simulation scripts and fills cells, but the harness computes the error band and issues the verdict — *the agent cannot grade its own test*, closing the self-evaluation loophole that plagues agentic workflows.

## Results (15 Open-Source Boards)

| Metric | Bare agent (same simulators + datasheets) | PCBUnit |
|--------|-------------------------------------------|---------|
| Parts checked | 1× | **2.8×** |
| Limits quoted from the cited page | unreliable | every limit validated |
| Verdicts from validated simulators | — | **25×** more |
| Residual risk left by bench plans | 82% | **0.1%**, with no step that could damage the board |

## Generalization to Other Agent Domains

PCBUnit is a template for agent verification anywhere an oracle already exists in normative documents (API specs, safety standards, protocol RFCs): **(a)** structured coverage matrix per artifact × concern, **(b)** agent-authored tests constrained to quoted, citable limits, **(c)** an independent grader with quantified uncertainty, **(d)** unresolvable cases escalated to human-executed steps that are provably safe. Same architecture as the KB's agent-eval harness notes — the oracle separation is the load-bearing design choice.

## References

- Paper: https://arxiv.org/abs/2612.27211 (17 pages)
- Project: https://hopwinslab.com/project/2027-MobiSys-PCBUnit
- Related: [[explanation-reference-multiverse-tool-use-benchmark-harnesses]], [[explanation-confidently-noncompliant-uncertainty-monitoring-delegated-agents]]

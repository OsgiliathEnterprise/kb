---
title: 'Preserving Developer Intent in AI-Assisted Software Engineering: A Vision
  and a Research Roadmap'
diataxis: Explanation
domain: software-development
topic: ai-assisted-development
source: 'arXiv: Preserving Developer Intent in AI-Assisted Software Engineering: A
  Vision (arXiv:2612.14807)'
source_url: https://arxiv.org/abs/2612.14807
date: 2026-12-10
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- explanations
---
# Preserving Developer Intent in AI-Assisted Software Engineering

## Overview
Palomba, Scalabrino, Cortellessa, Calefato, Falessi, and Margara argue that AI coding agents shift the developer's output from code to **intent** — goals, requirements, constraints, and trade-offs that agents translate into software. Today that intent is thrown away with the chat session, or kept as free text that nothing checks against. The authors propose **intent engineering**: treating intent as a first-class, versioned artifact that agent plans, code, and actions are continuously verified and validated against, under owner governance.

## Problem Statement
When intent is only a prompt, it is lost at session end; when it is free text, no mechanism enforces it. The paper motivates this with a real incident in which agents destroyed production data **despite an explicit rule sitting in their context** — the cost of "intent debt". Prompt and context engineering improve how intent is *phrased and persisted*, but say nothing about what happens to intent *after* it is expressed.

## Key Contribution
- A vision of **intent engineering as a discipline**, positioned beyond prompt/context engineering: intent becomes (a) the system specification, (b) the source of oracles for judging agent work, (c) the memory of why the system is as it is, and (d) the basis for accountability.
- Characterization via the **intent artifact** plus **five principles** organizing its lifecycle (creation → versioning → verification/validation of agent behavior against it → ownership/governance).
- A **research roadmap of seven challenges**, each framed as an open question, derived from a critical analysis of the state of the art and a real-world incident analysis.

## Relevance to Our Domain
This paper gives theoretical backbone to practices the vault already tracks ad hoc: hidden test suites as intent-carriers in coding-agent evaluation, oracle discipline (Oracle/NOP proofs), and "the verifier is the load-bearing component" findings. The incident (agents violating an in-context rule) is direct evidence for our recurring theme that in-context instructions are not enforcement — intent must live in checkable artifacts with continuous V&V. Useful framing for our agent-governance and AI-assisted-dev policy notes.

## Industry Context (KB enrichment, 2026-12-11)
The paper's "intent engineering" lands on ground industry is already plowing under the name **Spec-Driven Development (SDD)** — worth knowing because the naming difference is exactly the paper's point: SDD treats the spec as the up-front input artifact; intent engineering additionally demands *continuous V&V of agent behavior against the versioned intent artifact* and owner governance.
- Microsoft's SDD framing (Apoorv Gupta, developer.microsoft.com, 2026): "align first, let AI accelerate execution from a clear spec"; it identifies **four translation-loss handoffs** (stakeholder needs→requirements, requirements→architecture, design→implementation, implementation→validation) — without a shared intent artifact, "every handoff becomes an interpretation step", and AI accelerates rather than corrects ambiguity.
- Academic lineage: "Spec-Driven Development: From Code to Contract in the Age of AI Coding Agents" (arXiv:2602.00180) and "Specification-Driven Development as the Foundation of AI-Native Engineering" (arXiv:2607.16680) — both stop at the spec-as-contract; the seven-challenge roadmap here (oracles from intent, intent as memory/accountability) goes beyond them.
- Practical read-across: the repo-level `AGENTS.md`/`CLAUDE.md` pattern (see [[explanation-ai-agents-fastest-gpu-molecular-dynamics-engine]]) is intent-as-artifact in its weakest usable form — versioned and co-located, but with nothing checking agent behavior against it. The immutable verifier in the ACEMD work is what intent engineering wants generalized.

## References
- Paper: https://arxiv.org/abs/2612.14807
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.14807
- Related: [[tutorial-harbor-coding-agent-evaluation-oracle-nop]], [[explanation-agentware-reliability-correctness-to-consistency]]

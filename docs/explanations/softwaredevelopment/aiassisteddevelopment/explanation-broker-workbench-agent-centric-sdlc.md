---
title: 'Rebuilding an Enterprise Software Development Lifecycle Around Coding Agents:
  An Industrial Experience Report from the London Specialty Insurance Market'
diataxis: Explanation
domain: software-development
topic: ai-assisted-development
source: 'arXiv: Rebuilding an Enterprise Software Development Lifecycle Around Coding
  Agents: (arXiv:2612.15607)'
source_url: https://arxiv.org/abs/2612.15607
date: 2026-12-15
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- explanations
---
# Rebuilding an Enterprise Software Development Lifecycle Around Coding Agents: An Industrial Experience Report from the London Specialty Insurance Market

## Overview
Jansen, Kellerman, Owens, Siggers & McFadden (arXiv:2612.15607, cs.SE) report on delivering **Broker WorkBench**, a specialty insurance/reinsurance placement platform for the London market, where coding agents' collapse of software generation's marginal cost let the team abandon a Scrum-based, estimation-driven process for a continuous, agent-assisted lifecycle.

## The Four Emergent Practices
1. **Role-specialised agents replace delivery roles** — refinement, sizing, status reporting, and traceability were encoded as agents; ceremonies the agents revealed to have no remaining purpose were **retired, not automated**.
2. **Executable discovery** — domain experts build disposable prototypes; an agent pipeline converts them into behaviour-focused backlog items.
3. **Continuous pull-based flow replaces estimation** — sprint planning and sizing give way to pull-based flow with outcome tracking.
4. **Verification-centric quality model** — explicit, machine-checkable constraints (static types, schemas, a rules engine, automated tests) form the primary correctness gate, complemented by risk-based, layered human and agent review.

## Reported Outcomes (with the authors' own caveats)
Versus the project's original Scrum plan: delivery ~**12 months ahead of schedule** at ~**60% of the cost** of the larger team replaced. The authors explicitly frame these as **single-case, uncontrolled observations** and devote a section to threats to validity.

## Central Argument
Much Agile ceremony is a **proxy for low-bandwidth human communication**. When producing and testing a prototype becomes cheaper than estimating it, the proxy loses its justification — estimation existed because building was expensive; remove that scarcity and the ceremony's rationale dissolves.

## Relevance to Our Domain
A rare rigorous industrial datapoint for our AI-assisted-dev coverage: the transferable lesson is not "use coding agents" but the **verification gate redesign** — machine-checkable constraints become the correctness backbone precisely because generation is cheap, and human/agent review layers on top by risk tier. The retire-don't-automate heuristic and executable-discovery pipeline are directly adoptable patterns; the validity caveats should be quoted whenever these numbers are cited.

## Metadata (verified 2026-12-15)
- Submitted: 2026-12-09 (v1), cs.SE, license CC BY-SA 4.0
- DOI: https://doi.org/10.48550/arXiv.2612.15607
- Authors: Remo H. Jansen, Sarah Kellerman, Barry Owens, Anthony Siggers, Kiara McFadden

## References
- Paper: https://arxiv.org/abs/2612.15607
- HTML full text: https://arxiv.org/html/2612.15607v1
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.15607

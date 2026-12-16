---
title: 'Rebuilding an Enterprise Software Development Lifecycle Around Coding Agents:
  An Industrial Experience Report from the London Specialty Insurance Market'
diataxis: Explanation
domain: software-development
topic: ai-assisted-development
source: 'arXiv: Rebuilding an Enterprise Software Development Lifecycle Around Coding
  Agents: (arXiv:2612.15607)'
source_url: https://arxiv.org/abs/2612.15607
date: 2026-12-16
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

## Context & Mechanism Detail (added 2026-12-16, from full text)
- **Who/what:** built by **Marsh's UK Specialty team** under a sanctioned engineering-transformation programme codenamed **MOSAIC**; a human broker approves every placement. Business goal: compress London-market placement cycle time from ~2–4 weeks to days/hours.
- **Executable discovery pipeline:** prototypes live in a physically separate, governed repo ("on rails" sandbox with golden paths + production context); a **spec-capture agent interviews the domain expert** and maintains a living functional spec; on merge, an extraction agent reads issue + PR diff + discussion + **Playwright/MCP UI screenshots** to generate deduplicated behaviour-focused backlog items. Implementation is discarded; the **spec is the durable artifact** (spec-driven development). Human-in-the-loop at both ends.
- **Adversarial review agents (high-risk changes only):** security, performance (N+1/contention), and architecture agents that "attempt to falsify confidence", not approve — explicitly framed as flawed peers; verification layering is risk-calibrated (label edit ≠ auth change).
- **Why estimation died:** encoding the sizing agent revealed the estimate had **no downstream consumer** once sprints ended; agent throughput is highly non-linear, so point estimates added cost without predictive value. Only a t-shirt-size forecast survives — for management budget talks only, and it tracks Scrum-era velocity better than observed agentic throughput (so it's not used internally).

## Reading the Numbers (author caveats + external critique)
- The ~12-month saving is a **lower bound** (scope grew meanwhile); the ~60% figure is a like-for-like fully-loaded run-cost comparison, team halved (two-pizza → one-pizza). Plan-vs-actual is treated sceptically by the authors; the retrospective "same backlog, a year sooner, some items same-day" observation carries more evidential weight.
- Velocity was deliberately **retired as a forward-looking control metric**; reported throughput is backward-looking description only.
- **Threats to validity** (§6): single case, one regulated domain, executive sponsorship, participant-authored (observer bias), artifacts not shareable. Transferability hinges on a rare domain-expert profile (deep mastery + engagement + prototyping fluency).
- **External critiques:** alphaXiv notes no comparison arm (e.g., agents *within* Scrum), so no practice can be credited individually; Ivan Nosov's review flags the paper stating the cost claim two incompatible ways without reconciling them.

## Metadata (verified 2026-12-15)
- Submitted: 2026-12-09 (v1), cs.SE, license CC BY-SA 4.0
- DOI: https://doi.org/10.48550/arXiv.2612.15607
- Authors: Remo H. Jansen, Sarah Kellerman, Barry Owens, Anthony Siggers, Kiara McFadden

## References
- Paper: https://arxiv.org/abs/2612.15607
- HTML full text: https://arxiv.org/html/2612.15607v1
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.15607
- alphaXiv discussion: https://www.alphaxiv.org/abs/2612.15607
- Independent review (Ivan Nosov): https://nosov.ai/library/lib-2026-12-09-rebuilding-an-enterprise-software-development/
- Practice summary (WhatWeRun): https://whatwerun.dev/stacks/marsh-broker-workbench-agentic-sdlc

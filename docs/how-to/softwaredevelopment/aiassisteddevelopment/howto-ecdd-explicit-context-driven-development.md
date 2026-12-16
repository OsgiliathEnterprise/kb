---
title: 'Running ECDD: Explicit Context-Driven Development for AI-Assisted Programming'
diataxis: How-to Guide
domain: software-development
topic: ai-assisted-development
source: 'arXiv: Explicit Context-Driven Development: From Vibe Coding to Verifiable
  Workflows in AI-Augmented Programming (arXiv:2612.24509)'
source_url: https://arxiv.org/abs/2612.24509
date: 2026-12-16
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- how-to
---
## Grounding note
*2026-12-16 full-text verification (arXiv HTML): the enricher's original note described a nonexistent "contract-binding agent harness" and SWE-bench figures (50.0%/27.5%) that appear nowhere in the paper; the paper is ECDD = Explicit **Context**-Driven Development. This note was rewritten from the paper's actual content.*

## What ECDD is
A reusable, **artifact-centric methodology** that counters "vibe coding" failure modes — context loss, architectural drift, weak traceability — by externalizing prompts and project state into version-controlled files, making every intermediate decision explicit, diffable and reusable.

## Input
- A software project driven by LLM agents (any assistant: Copilot, CLI agents)
- A Git repository to hold the governance artifacts

## Procedure
1. **Create `project_definition.md`** — the durable root artifact: goals, architecture, constraints, conventions. Every agent session starts by loading it instead of relying on chat memory.
2. **Establish Prompt-Driven AI Governance** — encode how agents may act (scope, style, forbidden changes) in tool-scoped instruction files (e.g. `.github/copilot-instructions.md`), versioned with the code.
3. **Run the five-phase workflow** per unit of work:
   - **Define** — state the problem and acceptance criteria as an artifact;
   - **Plan** — record the approach as a reviewable diff, before code;
   - **Elaborate** — expand the plan into concrete work packages;
   - **Scope** — bound each work package (files, interfaces, non-goals);
   - **Implement** — agents generate code only inside a scoped work package.
4. **Auditable Task & State Management** — keep **append-only logs** of decisions and task state as version-controlled files; the agent reads state from files, never from conversational memory alone.
5. **Review artifacts, not transcripts** — human review targets the diffs of definitions, plans and work packages; acceptance is recorded by committing them.

## Output
A repository where prompts, project state, plans and task history are version-controlled artifacts; every generated change is traceable to a scoped work package.

## Verification
- Re-open a fresh agent session with empty chat history: the session must be fully re-groundable from `project_definition.md` + logs alone.
- Every merged change maps to a committed work package (traceability check).
- Architectural drift review: `git log -- project_definition.md` shows intent changes as explicit diffs rather than silent divergence.

## Caveats
No quantitative benchmark is claimed by the paper; SWE-bench appears only as related-work context. Treat ECDD as an auditability methodology, not a measured performance gain.

## Related
- howto-ai-coding-agent-guardrails / KB `software-development/ai-assisted-development/` notes

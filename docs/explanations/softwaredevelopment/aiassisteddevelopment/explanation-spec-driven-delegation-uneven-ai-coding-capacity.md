---
title: 'Spec-Driven Delegation: Governing Uneven AI Coding Capacity with a Markdown
  Contract'
diataxis: Explanation
domain: software-development
topic: ai-assisted-development
source: DZone AI/ML
source_url: https://dzone.com/articles/github-copilot-capacity-sharing
date: 2026-12-03
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- explanations
---
# Spec-Driven Delegation: Governing Uneven AI Coding Capacity with a Markdown Contract

AI coding capacity rarely lands evenly across a team. Copilot typically arrives as per-user credits or per-user budgets set on top of the organization pool — some developers burn through theirs in week one, others end the period with leftovers, and nobody's leftover helps the colleague who ran out: paid-for capacity sitting idle next to people who could use it. The usual workaround (a chat favor: "can you run this through Copilot for me?") breaks down as a habit — half context transferred, the helper spends their own allowance on clarifying questions, and the decisions live in a conversation nobody else will ever read.

The pattern described by Wallace Espindola (DZone, Dec 2026) is **spec-driven development applied to a staffing problem**: only a *specification* moves between people; no tokens, credits, licenses, or accounts ever transfer.

## The model in one paragraph

A developer who owns a piece of work but lacks AI capacity (**owner**) writes the task as a Markdown file in the repository. A **reviewer** checks it against a definition of ready *before any credits are spent*. A colleague with spare Copilot capacity (**delegate**) implements it with their own seat, runs the tests, and writes implementation notes back into the same file. The owner validates the result, makes the final commit, and opens the PR through the normal CI/CD pipeline.

## How it maps onto GitHub Spec Kit

Spec Kit packages spec-driven development as agent commands — `uv tool install specify-cli`, then `specify init <project> --integration copilot`, with `/speckit-constitution` once per project and `/speckit-specify` → `/speckit-plan` → `/speckit-tasks` → `/speckit-implement` → `/speckit-converge` per feature (implement/converge repeat until "Converged"). In Spec Kit one person drives every step; this pattern splits the same steps across roles, so the spec is simultaneously the agent input *and* the human-to-human handoff:

| Spec Kit step | In this process | Who |
| --- | --- | --- |
| Constitution | Team standards in `/docs` and `.github/copilot-instructions.md` | Team / tech leads |
| Specify | Business requirements written up as a task | Owner |
| Plan + tasks | The approved `TASK-NNN.md` file | Owner writes, reviewer approves |
| Implement | The Copilot session that spends credits | Delegate |
| Converge | Validation loop until result matches spec | Owner (+ delegate for iterations) |

Teams already on Spec Kit keep the commands and add the role split; teams that aren't can use the plain Markdown template from the [companion repository](https://github.com/wallaceespindola/share-tokens-using-spec-driven-dev) (PRD, task template, a worked `TASK-042` example, architecture/coding/testing guides).

## Accountability: the RACI that keeps it honest

The RACI matrix from the PRD (columns: Business / Owner / Reviewer / Delegate / CI-CD):

| Activity | Biz | Owner | Reviewer | Delegate | CI/CD |
| --- | --- | --- | --- | --- | --- |
| Requirements & acceptance criteria | R/A | C | I | | |
| Write `TASK-NNN.md`, open issue | C | R/A | | | |
| Check definition of ready | | C | R/A | | |
| Choose a delegate | | R/A | | C | |
| Implement with Copilot (code, tests, docs) | | A | | R | |
| Run full test suite before handback | | A | | R | |
| Fill in implementation notes | | A | | R | |
| Validate the result | C | R/A | | C | |
| Final commit and pull request | | R/A | | | |
| Build, tests, scans, quality gates | | I | | | R |
| Promote reusable notes into `/docs` | | R/A | C | C | |

The structural point: **the Owner column carries "A" on nearly every row.** Accountability does not follow whoever held the Copilot license — it stays with the person who knows the domain, wrote the spec, and will maintain the code afterward. The reviewer's role is deliberately narrow: they review the *specification* before credits are spent, not the code; code review still happens on the PR through existing rules.

## The specification as an interface

The task file is treated like an API contract between two services — here, a person and a person-plus-AI — where both sides can work without knowing the other's internals as long as both honor the contract. `TASK-042` from the companion repo shows the shape: status/owner/reviewer/delegate/issue header, then **Objective**, **Expected behavior** (numbered steps), **Architecture constraints** (links to `ARCHITECTURE.md`, `CODING_GUIDE.md`, "do not bypass service boundaries"), and checkable **Acceptance criteria**.

## Signals that tell you whether it earns its overhead

Knowledge must live in `/docs` and `.github`, not in chat sessions — if the process produces decisions only inside Copilot conversations, it has failed at its core job. The PRD defines a small set of signals for measuring whether the governance overhead pays off (task cycle time, rework rate, idle-vs-used capacity).

## Caveats

This is a **proposed process** — the author explicitly states there are no adoption numbers from a live rollout and declines to invent any. It also assumes a team where some members have spare capacity at all; it redistributes work, it does not create credits.

## References

- [Spec-Driven Delegation: Governing Uneven AI Coding Capacity — DZone (Wallace Espindola, Dec 2026)](https://dzone.com/articles/github-copilot-capacity-sharing)
- [Companion repository: PRD, task template, TASK-042, team guides](https://github.com/wallaceespindola/share-tokens-using-spec-driven-dev)
- [GitHub Spec Kit](https://github.com/github/spec-kit)

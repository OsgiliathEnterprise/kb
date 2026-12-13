---
title: 'Why Johnny Can''''t Vibe: The Competence Paradox of AI-Assisted Software Development'
diataxis: Explanation
domain: software-development
topic: ai-assisted-development
source: 'arXiv: Why Johnny Can''''t Vibe: The Competence Paradox of AI-Assisted Software
  Development (arXiv:2611.36449)'
source_url: https://arxiv.org/abs/2611.36449
date: 2026-11-30
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- explanations
---
# Why Johnny Can't Vibe: The Competence Paradox of AI-Assisted Software Development

## Overview

A mixed-methods empirical study asking where the work *actually* went after LLMs started writing code. The premise is that models generate code but not the responsibility that writing it carried — so the effort AI-assisted development was supposed to remove does not disappear, it relocates. Studied with Bangladeshi developers: 116 survey respondents plus contextual inquiry and interviews with 14 developers building an application using their own tooling. (29 pages, 9 figures; arXiv:2611.36449, cs.SE/cs.HC, 26 Nov 2026.)

## Problem Statement

Vibe coding is marketed as flattening expertise — anyone can ship software by describing it. But if the saved time goes somewhere, where? And does "everyone can now do it" actually hold, or does a hidden second skill emerge that separates effective users from everyone else?

## Key Findings

- **Planning migrates into agent-readable files.** Developers moved planning work into instruction files that the agent reads automatically — but these files are written and *never validated*, becoming an undocumented artifact class.
- **Delegation boundaries are deliberate, not default.** Effective developers consciously decide what to hand to the agent versus keep for themselves; the boundary is a skill in its own right.
- **Token cost becomes an active constraint** in day-to-day workflow decisions, not just a billing line.
- **Verification absorbs most of the saved time.** The hours AI saves on writing are largely re-spent checking what it wrote — consistent with our "passing tests is not enough" notes (SWE-Gate).
- **Comprehension tracks authorship or shared convention, not seniority.** Developers understood code they had written or that followed team conventions; careful reading correlated with *less* automation bias and *fewer accepted bugs*.

## The Competence Paradox

The paper's central claim: a tool marketed as flattening expertise instead **rewards a second, undocumented expertise in operating it**. Seniority no longer predicts who is effective — operating fluency (file hygiene, delegation boundaries, verification discipline) does. This is visible concretely in the instruction files teams write but never validate: they are where the hidden expertise lives and where it silently rots.

## Design Implications and Better Skills

The authors translate findings into design implications and embody them in **Better Skills**, a proof-of-concept skill generator — i.e., tooling that helps teams produce validated, maintainable instruction files rather than accumulating unvalidated ones.

## Relevance to Our Domain

- Direct companion to our *Comprehension Gap* note (2611.24216): both show AI-assisted development shifts cognitive load from writing to understanding/verification, but this study adds the *operational* layer — files, delegation boundaries, token economics.
- The unvalidated instruction-file finding is a concrete instance of our agent-skills staleness theme (skills go stale; energy smells need repair): AGENTS.md-style files are skills that nobody re-tests.
- Practical takeaway for teams: treat agent-readable planning files as code — review them, validate them, and expect verification to be the dominant cost line in AI-assisted workflows.

## References

- Paper: https://arxiv.org/abs/2611.36449
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.36449
- Related KB notes: [Comprehension Gap in LLM-Assisted Software Development](explanation-comprehension-gap-llm-assisted-development.md), [Higher-Scoring Coding Models Did Not Get More Work Done]

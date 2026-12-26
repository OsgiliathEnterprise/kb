---
title: 'When AI Writes the Code: Rethinking the Software Engineering Curriculum'
diataxis: Tutorial
domain: developer-tools-practices
topic: ai-coding-agents
source: arXiv
source_url: https://arxiv.org/abs/2612.32431
date: 2026-12-19
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- tutorials
---
# When AI Writes the Code: Rethinking the Software Engineering Curriculum

## Overview
This paper identifies fourteen competencies for AI-assisted software development and checks whether reference curricula and real course syllabi teach them. This KB note turns the framework into a short learning walkthrough with two practical exercises. The exercises are an adaptation for teaching, not a verbatim reproduction of the paper's assessment boxes.

## Problem Statement
Courses often state rules about whether students may use AI more clearly than they state what students must be able to do with AI output. SWEBOK v4 and CS2023 do not list the paper's AI-specific competencies as topics or learning outcomes, although CS2023's separate generative-AI guidance discusses verification and code comprehension.

## Key Contribution
- A systematic literature review supports fourteen competencies covering decisions before, during, and after generation.
- Twelve of the fourteen are interpreted as forms of human oversight.
- An analysis of 109 globally distributed courses finds that only ten state any of the competencies, only six link one to AI, and eight competencies appear in no course.
- Twenty-six courses publish an AI-use policy, while the paper proposes existing curricular locations and assessment tasks for the competencies.

## Learning Sequence
### Before generation: C-01 to C-03
1. Decide whether the activity is suitable for an assistant, which assistant to use, and when not to use one.
2. Decompose the task into parts that the assistant can complete and a human can check.
3. Protect proprietary, personal, and client-confidential material when supplying context.

### During generation: C-04 to C-06
4. Compose and iteratively refine the prompt and context needed for usable output.
5. Write code, documentation, and instructions that an AI assistant or agent can use.
6. Recognize when further prompting is unlikely to improve the result and change approach.

### After generation: C-07 to C-14
7. Verify that generated code does what the task requires before it enters the codebase.
8. Judge whether generated tests exercise the behaviour they claim to.
9. Detect security weaknesses in generated code before production.
10. Match scrutiny to reliability and the stakes of the change.
11. Read and explain code written by others well enough to maintain and debug it.
12. Adapt generated code to the project's conventions, architecture, and constraints.
13. Decide whether to repair generated code or discard it and write the code oneself.
14. Record the AI contribution so later readers can trace it, and remain answerable for it.

## Exercise 1: Evaluate Generated Tests (C-08)
Given a written requirement and a test suite produced by an assistant, identify each behaviour the tests claim to check. Determine whether a passing suite demonstrates that behaviour or merely shows that the tests ran. List missing cases and explain what additional evidence would be needed.

Learning outcome: judge whether AI-generated tests exercise the specified behaviour.

Suggested separate marks: one for identifying the covered and uncovered behaviour, and one for justifying the adequacy judgement.

## Exercise 2: Repair or Rewrite (C-13)
Given a flawed generated module, compare the effort and risk of patching it with the effort and risk of discarding it and writing a new version. Choose one option and justify the decision using project conventions, maintainability, and verification cost. If prompts are collected, also decide whether another prompting iteration is likely to help.

Learning outcome: decide whether to repair or rewrite AI-generated code.

Suggested separate marks: one for the repair-versus-rewrite decision and one for the evidence-based justification.

## Results and Curriculum Findings
- The study analysed 109 software engineering courses from 29 countries or territories.
- It identified 14 competencies, interpreted 12 as forms of human oversight, and found that 13 are AI-specific.
- Only 10 of 109 course documents state any of the fourteen competencies; only 6 link a competency to AI.
- Eight competencies are stated in no course in the sample.
- Twenty-six course documents publish an AI-use policy, and only two both publish a policy and state a competency.
- Ten competencies have an established SWEBOK v4 or CS2023 topic that could host the central activity. These are proposed teaching locations, not evidence that the reference documents already state the complete competencies.
- The paper maps each competency to existing SWEBOK or CS2023 topics and provides two illustrative assessment tasks for generated tests and generated code.

## Relevance to Our Domain
The walkthrough is useful for instructors and for engineers learning to work with coding agents. Its main message is that AI assistance does not remove engineering accountability: selecting context, verifying artefacts, reviewing security, choosing repair versus rewrite, and recording contributions remain human competencies.

## References
- Paper: https://arxiv.org/abs/2612.32431
- HTML: https://arxiv.org/html/2612.32431
- PDF: https://arxiv.org/pdf/2612.32431
- Replication package: https://doi.org/10.5281/zenodo.25423870
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.32431

## Grounding
Checked on 2026-12-26 against the arXiv full HTML and PDF, including the course counts, competency interpretation, and proposed teaching locations. Earlier abstract-only grounding was upgraded to full-text verification.

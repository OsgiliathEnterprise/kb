---
title: 'Digital Nudges for Secure Development: A Controlled Experiment on LLM-Assisted
  Coding'
diataxis: Explanation
domain: software-development
topic: ai-assisted-development
source: 'arXiv: Digital Nudges for Secure Development: A Controlled Experiment on
  LLM-Assisted Coding (arXiv:2612.37424)'
source_url: https://arxiv.org/abs/2612.37424
date: '2026-12-23'
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- explanations
---
# Digital Nudges for Secure Development: A Controlled Experiment on LLM-Assisted Coding

## Overview

This controlled study asks whether small interface interventions can make developers use security scanners more often when an LLM coding assistant is part of the workflow. Risk-framed digital nudges are compared with non-risk-framed versions in a between-subjects experiment with 97 practitioners and three security tasks. The work concerns human behavior around AI-assisted development, rather than a new scanner or a claim that a model automatically becomes secure.

## Problem Statement

Developers can accept LLM-generated code without applying available security checks. A technical scanner only helps if it is used, and a generic prompt to “be careful” may not change behavior. The paper tests whether framing the nudge around risk produces more scanner-mediated code changes than a neutral framing.

## Key Contribution

- A between-subjects controlled experiment with **97 practitioners**.
- Risk-framed versus non-risk-framed nudges encouraging use of a Static Analysis Tool (SAT) to find weaknesses in LLM-generated code.
- Three custom security tasks delivered through a web interface.
- Pre- and post-study questionnaires covering risk tolerance, self-efficacy and trust.

## Technical Approach

Participants complete the tasks in a controlled web environment. The nudge wording is the manipulated factor; scanner-mediated code changes are the behavioral outcome. Questionnaires and behavioral intentions are analyzed separately so that changes in attitudes are not confused with actual scanner use.

## Results

Risk-framed nudges produce significantly more scanner-mediated code changes than non-risk-framed nudges. Trust increases significantly after the second nudge but not after the first. The study finds no association between scanner-mediated changes and risk tolerance, self-efficacy or changes in trust. Increases in self-efficacy are, however, associated with behavioral intention. The paper therefore supports risk framing as a way to promote security-aware behavior and suggests self-efficacy as a possible factor in making that behavior durable.

## Relevance to Our Domain

Relevant to secure AI-assisted development because it evaluates the human side of scanner adoption. It should not be read as proof that risk framing reduces vulnerabilities in production; the measured outcome is scanner-mediated behavior. The result is useful when designing developer tooling, security prompts and adoption metrics around coding assistants.

## References

- Paper: https://arxiv.org/abs/2612.37424
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.37424
---
title: 'SkillSpector: A Pre-Publication Security Control for Agent Skills'
diataxis: How-to Guide
domain: security-privacy
topic: supply-chain
source: 'arXiv: SkillSpector: A Pre-Publication Security Control for Agent Skills
  (arXiv:2612.38115)'
source_url: https://arxiv.org/abs/2612.38115
date: 2026-12-24
keywords:
- knowledge-base
- supply-chain
- security-privacy
- how-to
---
# Scan Agent Skills before Publication with SkillSpector

## Overview

SkillSpector is a pre-publication security scanner for agent skills. Agent skills package procedural knowledge for LLM agents and can include natural-language instructions, activation metadata, permission declarations, dependencies, and executable helper code. SkillSpector normalizes a skill bundle into a shared state and applies deterministic analyzers, with optional LLM-based analyzers kept advisory for human review.

## Problem Statement

- Agent skills create a software supply-chain surface because a skill can combine instructions, metadata, permissions, dependencies, and code.
- Existing scanners rarely reason across all of these elements together.
- Teams need a way to make skill risk visible, reviewable, and actionable before publication or installation.

## Procedure

1. **Normalize the skill bundle** into the scanner's shared state.
2. **Run deterministic analyzers:** static pattern detectors, AST and taint analyzers, manifest consistency checks, metadata poisoning checks, and supply-chain checks.
3. **Optionally run LLM-backed semantic analyzers** as advisory signals for human review; do not treat them as the enforcement core.
4. **Review the outputs** in terminal, JSON, Markdown, or SARIF format, along with the 0–100 risk score.
5. **Perform functional validation** of the distinct skill risk surfaces.
6. **Resolve findings before publication or installation**, using the deterministic results as the enforcement baseline.

## Key Contribution

- A pre-publication scanner whose taxonomy is grounded in OWASP guidance for LLM and agentic AI applications, MITRE ATLAS, and OSV vulnerability data.
- **64 rule patterns across 16 categories.**
- Multiple output formats and a 0–100 risk score.
- Deterministic analyzers form the enforcement core; LLM-backed analyzers are advisory.

## Evaluation and Limitations

- Functional validation exercises distinct skill risk surfaces.
- An unlabeled **178-skill field exercise** checks operability on real skill layouts.
- A **1,058-trace internal CI/CD analysis** characterizes finding distribution and reviewer workload on a benign-skewed catalog.
- The authors do not claim precision, recall, or ecosystem-scale accuracy without a labeled corpus.

## Relevance to Our Domain

This is relevant to supply-chain security for AI agents. It provides a concrete pre-publication control for agent skills and an explicit warning that scanner outputs should support human review rather than be treated as proven ecosystem-scale detection accuracy.

## References

- Paper: https://arxiv.org/abs/2612.38115
- Code: https://github.com/NVIDIA/SkillSpector
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.38115

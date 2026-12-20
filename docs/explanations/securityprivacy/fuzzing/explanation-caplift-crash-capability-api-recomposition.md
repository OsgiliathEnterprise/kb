---
title: CapLift — Breaking the Harness Ceiling in Crash Capability Assessment
diataxis: Explanation
domain: security-privacy
topic: fuzzing
source: 'arXiv: Breaking the Harness Ceiling: Formalizing Crash Capabilities with API Recomposition (arXiv:2612.27850)'
source_url: https://arxiv.org/abs/2612.27850
arxiv_id: '2612.27850'
date: 2026-12-20
keywords:
- knowledge-base
- fuzzing
- security-privacy
- vulnerability-management
- explanations
visibility: public
---
# CapLift: Formalizing Crash Capabilities with API Recomposition

## Overview

A fuzzer crash is only half a triage answer. The hard question — "what can this memory corruption actually do?" — is usually answered by varying inputs **inside the fuzzing harness that found the bug**. CapLift argues that this confines triage to a ceiling set by the harness itself: if the harness never calls a certain API, input mutation alone can never reveal the consequences that API call would have triggered. The paper's insight is that the harness, not just the input, is a search dimension.

## Problem Statement

Crash triage for memory-safety bugs in C/C++ libraries is bottlenecked by capability assessment. Existing techniques treat the API call sequence as fixed and search only the input space. But in real libraries, which additional APIs get invoked changes *which objects a faulty access can reach* and *how the accessed data is subsequently used*. A crash that looks benign under one usage pattern can be exploitable under another — invisible to harness-constrained input search.

## Key Contribution

- **Capability formalization**: an eight-attribute profile tying a target memory access to its observed effects under a *given API usage*, turning a vague triage judgment into a checkable specification.
- **Reformulation as search**: capability assessment becomes "find an API sequence + input such that the access/effect conditions hold" — a searchable constraint problem rather than an inspection task.
- **API recomposition**: sequences are composed from dependencies, state updates, and data-flow relations recovered via path-sensitive static analysis, then fed to automatic harness generation.
- **Constraint solving + execution feedback** per generated harness to synthesize inputs that satisfy the formalized conditions.

## Technical Approach

Pipeline: (1) path-sensitive analysis recovers how APIs relate through dependencies, state updates and data flow; (2) the analyst's capability question is expressed as an eight-attribute profile (access target, observed effect, under-what-usage); (3) CapLift composes candidate API sequences from the recovered relations, auto-generates a harness per sequence, and drives a solver with execution feedback until the profile conditions are satisfied. Success means a demonstrated capability that the original harness could never have exposed.

## Results

Evaluated on CVE-reported vulnerabilities in real-world libraries, CapLift uncovers crash capabilities beyond the reach of the harnesses in which the bugs were originally found — i.e., strictly more than input-only triage achieves on the same corpus.

## Relevance to Our Domain

For vulnerability management, the "harness ceiling" is a general triage bias worth internalizing: **a crash's assessed severity is bounded by the calling context you happened to fuzz in**. Teams that gate bug severity on default-harness reproduction systematically under-rate memory corruptions in libraries with rich API surfaces. The eight-attribute profile is also a useful vocabulary for writing up crash exploitation claims.

## References

- Paper: https://arxiv.org/abs/2612.27850
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.27850?fields=title,citationCount,year
- Related: KB notes in `explanations/securityprivacy/fuzzing/` and `explanations/securityprivacy/vulnerabilitymanagement/`

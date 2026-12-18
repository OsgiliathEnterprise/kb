---
title: Nobody Reads the Code Anymore — Why AI-Written Code Breaks Review-Based Governance
diataxis: Explanation
domain: software-development
topic: ai-assisted-development
source: 'arXiv: Nobody Reads the Code Anymore. Time for Software Engineering! (arXiv:2612.26924)'
source_url: https://arxiv.org/abs/2612.26924
date: 2026-12-18
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- explanations
---
# Nobody Reads the Code Anymore — The Verification Bottleneck When AI Writes the Code

## Overview
An eleven-author CACM viewpoint piece (Gousios, Krintz, Notkin, Ernst, Gay, Jackson, Sadowski, Bodik and colleagues) documents a quiet inversion in software practice: when AI writes most of the code, the scarce resource is no longer *production* but **verification**. Because no human reads most generated code, programs drift into black-box status — not by design, but through sheer volume — and the review-based governance model the profession relies on stops functioning.

## Problem Statement
Software engineering governance was built on the assumption that a human reads and understands the code being merged. AI-generated volume breaks that assumption at three levels: (1) reviewers rubber-stamp what they cannot read at speed; (2) authors themselves never build a mental model of what the agent emitted; (3) accountability chains dissolve — when a black box fails, there is no "engineer who understood it" to hold the knowledge. The result is code that is *produced, executed, deployed — and never truly read*.

## Key Arguments
- **Volume asymmetry**: generation is now near-free, verification is not; every discipline that got cheap production without new verification practices ended in quality collapse.
- **Black boxes by attrition**: legacy systems are black boxes because original authors left; AI systems become black boxes at birth.
- **Review-as-theater**: human code review cannot scale to machine-rate output, so it degrades into a compliance ritual rather than a correctness gate.
- **The call to action**: treat software engineering as a discipline of *trustworthy generation* — independent verification (testing, formal methods, static analysis as first-class gates), process standards, and explicit engineering responsibility rather than author-heroics.

## Position in the Field
This is a policy/position paper, not empirical research — its force comes from authorship (a broad PL/SE consensus) and its CACM venue. It reframes the "AI code quality" debate from model capability to **process and institutional design**: the fix is sociotechnical (verification infrastructure + accountability) rather than "better prompts".

## Relevance to Our Domain
Serves as the conceptual umbrella for our AI-assisted-dev coverage: our code-review reliability work ([[reference-ccfbench-llm-code-review-reliability]]) and agent-written-code verification ([[how-to-writer-reviewer-agents-tapeless-adjoints]]) are exactly the "independent verification" responses this paper calls for. For platform governance: it justifies investing in verification gates (CI property tests, static analysis, differential testing) as *the* capacity constraint of AI-first engineering orgs.

## References
- Paper: https://arxiv.org/abs/2612.26924
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.26924
- Related: reference-ccfbench-llm-code-review-reliability, how-to-writer-reviewer-agents-tapeless-adjoints

---
title: Generation of Cryptography Algorithms Using AI Agents
diataxis: Explanation
domain: security-privacy
topic: cryptographic-primitives
source: 'arXiv: Generation of Cryptography Algorithms Using AI Agents (arXiv:2612.05468)'
source_url: https://arxiv.org/abs/2612.05468
date: 2026-12-05
keywords:
- knowledge-base
- cryptographic-primitives
- security-privacy
- explanations
---
# Generation of Cryptography Algorithms Using AI Agents

## Overview
Designing a cryptographic algorithm for a stated security requirement — such as resistance to a cryptanalytically relevant quantum computer (CRQC) — is today a slow, expert-driven process. This conceptual paper proposes *generative cryptography*: the automatic or semi-automatic generation of candidate cryptographic algorithms from a stated goal, the hardness assumptions that goal needs, and the hard mathematical problems that support those assumptions. In semi-automatic mode, AI models act as a "crypto copilot" assisting a human team.

## Problem Statement
The current pipeline — experts manually searching for suitable hard problems, deriving assumptions, constructing algorithms, and validating them — is too slow to keep pace with shifting threat models (quantum computing, ML-based cryptanalysis). The paper asks whether agentic AI can run that pipeline end-to-end, or at least carry most of it.

## Key Contribution
- A definition of the elements of a *cryptography artifact*: goals, assumptions, and hard problems, represented as graphs — a structured model that makes generated algorithms inspectable and comparable.
- A 19-step discovery pipeline from request interpretation to packaging and documentation, executed by three cooperating multi-agent systems: one for generation, one for testing and validation, one for patching.
- A validation stack combining agentic frameworks, retrieval-augmented generation, fine-tuned models, automated testing, automated theorem proving, adversarial AI agents, and human experts.
- Two methods of *generative mathematics* for finding hard problems; the second operates on a problem graph with a partially ordered lattice of problems.
- A framing that treats quantum-safe and AI-safe cryptography as separate requirements depending on the threat model, plus a survey of ML-based cryptanalysis from 1991 to November 2026.

## Technical Approach
The pipeline is explicit about where each agent type contributes: generation agents propose assumptions/problems/algorithms; validation agents test them (automated tests plus theorem proving); patching agents repair failures. Retrieval-augmented generation grounds proposals in existing cryptography literature, and adversarial agents stress-test candidates before human experts sign off. Hallucination and bias are flagged as risks at every step — the paper is candid that this is a conceptual design without an implementation.

## Results
No implementation results — the paper presents the idea, its structure, and open issues. Its value is architectural: it defines what "AI-designed cryptography" would have to look like (artifact model + pipeline + validation stack) before anyone can evaluate claims in this space.

## Relevance to Our Domain
For our cryptographic-primitives coverage, this is a design-space paper for a new paradigm: if AI agents start proposing post-quantum candidates, reviewers will need the artifact model (goals/assumptions/problems as graphs) to audit them. The separation of quantum-safe vs AI-safe requirements is a useful threat-modeling frame. Cross-links: our ML-KEM deployment notes (post-quantum Wi-Fi key establishment, TLS scanner dataset) cover the *adoption* side; this covers the *supply* side.

## References
- Paper: https://arxiv.org/abs/2612.05468
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.05468

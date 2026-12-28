---
title: Classical Obfuscation of Quantum Channels — reusable programs and iO
diataxis: Explanation
domain: security-privacy
topic: quantum-cryptography
source: arXiv
source_url: https://arxiv.org/abs/2612.41419
date: 2026-12-28
keywords:
- knowledge-base
- quantum-cryptography
- security-privacy
- explanations
---
# Classical Obfuscation of Quantum Channels

## Overview

The paper constructs a reusable, non-interactive classical obfuscator for polynomial-size quantum circuits in the classical oracle model. An obfuscated program is a public string plus hidden classical functions that can be queried in superposition. Its evaluation applies the target channel with exponentially small error, including on entangled inputs, and requires no quantum memory between uses.

## Problem Statement

Earlier obfuscators for general quantum circuits produced a quantum state containing authenticated magic states. That approach does not give the same reusable classical-program behavior. The open problem is how to obtain simulation-based security and indistinguishability obfuscation while allowing repeated, inverse, and complex-conjugate queries.

## Key Contribution

- Prepares a circuit-independent state by querying hidden classical functions.
- Teleports every circuit gate, including non-Clifford gates, through Bell pairs.
- Performs measurements through further queries, avoiding persistent quantum memory.
- Proves security against an ideal functionality for forward, inverse, and complex-conjugate queries to a random Stinespring dilation.
- Derives indistinguishability obfuscation for circuits whose channels are negligibly close, together with necessity and plain-model impossibility results.

## Technical Approach

The construction assumes post-quantum one-way functions in the classical oracle model. Security is defined relative to an ideal functionality rather than only against a single adversarial query pattern. The paper also shows that any correct classical obfuscator can implement this ideal functionality efficiently, giving an oracle-model analogue of best-possible classical obfuscation.

## Results and Scope

- In the classical oracle model, a reusable quantum state of superlogarithmic size is necessary and sufficient for security without conjugate queries under the stated assumption.
- In the plain model, even with conjugate queries, no correct classical obfuscator achieves simulation-based security for an explicit family of one-qubit phase gates.
- For that family, correct plain-model indistinguishability obfuscation implies post-quantum one-way functions.

These are theoretical oracle-model and impossibility results, not a claim of a deployable general quantum-circuit obfuscation system.

## Relevance to Our Domain

The note fits quantum-cryptography coverage because it connects classical program obfuscation, reusable quantum evaluation, Stinespring dilations, and post-quantum assumptions. It also clarifies the important distinction between oracle-model security and plain-model deployment.

## References

- Paper: https://arxiv.org/abs/2612.41419
- PDF: https://arxiv.org/pdf/2612.41419
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41419

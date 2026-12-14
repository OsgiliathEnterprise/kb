---
title: Petri-Net-Guided LLM Test Generation for Concurrent Stateful APIs
diataxis: How-to Guide
domain: software-engineering
topic: ai-assisted-dev
source: arXiv
source_url: https://arxiv.org/abs/2607.21530
date: 2026-07-23
keywords:
- knowledge-base
- ai-assisted-dev
- software-engineering
- how-to
---
# From Resource Flow to Executable Tests: Petri-Net-Guided LLM Test Generation

## Overview

This paper presents a methodology that combines formal methods (Petri nets) with large language models to generate high-quality executable tests for concurrent, stateful Rust APIs. The approach addresses a key gap: LLMs can synthesize test code but often produce shallow or semantically invalid tests, while formal testing methods provide semantic rigor but require substantial manual effort to concretize into executable code. By using Petri nets as an intermediate representation, the method guides LLM code synthesis with formal guarantees about resource lifecycle, state transitions, and concurrency patterns.

## Problem Statement

Testing concurrent stateful APIs is notoriously difficult because these systems expose behavior through:

- **Evolving resource ownership**: Resources are created, transferred, and destroyed across API calls
- **Lifecycle states**: Resources transition through valid/invalid states with specific preconditions
- **Competing interleavings**: Concurrent execution creates non-deterministic orderings that can expose bugs

LLM-generated tests tend to:
- Violate API preconditions (e.g., calling methods on invalid resource states)
- Remain shallow (testing only happy-path sequential execution)
- Reduce concurrency to accidental sequential traces (missing the actual concurrent bugs)

Conversely, model-based testing provides semantic control but typically requires substantial handwritten glue code to turn abstract scenarios into executable tests.

## Key Contribution

- **Petri-net intermediate representation**: API resources, lifecycle conditions, and causal dependencies are modeled as colored tokens and transitions in a Petri net
- **Three-tier scenario generation**: Derives legal deep-state scenarios, near-legal boundary scenarios, and partial-order concurrent scenarios
- **Local-faithfulness contract**: Ensures that LLM-synthesized test code preserves the modeled intent from the Petri net
- **Structural repair loop**: Automatically fixes deviations between the Petri-net model and the generated test code
- **Schedule shaping**: Prioritizes high-conflict concurrency skeletons for systematic exploration
- **Layered semantic oracle**: Distinguishes between test synthesis failures and genuine API behavior violations

## Technical Approach

The methodology follows a three-phase pipeline:

1. **Modeling Phase**: The target API's resource lifecycle, state transitions, and causal dependencies are encoded as a colored Petri net. Resources become tokens, API methods become transitions, and lifecycle constraints become place invariants.

2. **Scenario Derivation Phase**: The Petri net is analyzed to derive three categories of test scenarios:
   - *Legal deep-state*: Scenarios that exercise deep, valid API states
   - *Near-legal*: Scenarios that probe boundary conditions just outside valid states
   - *Partial-order concurrent*: Scenarios that explore different interleavings of concurrent operations

3. **Code Synthesis Phase**: Each scenario serves as a constrained intermediate representation for LLM-based code generation. A local-faithfulness contract ensures the generated Rust test code matches the Petri-net model's intent, and a structural repair loop fixes any deviations.

## Results

The methodology was validated on concurrent stateful Rust APIs. Key outcomes:

- Generated tests achieve deeper state coverage than LLM-only approaches
- Concurrency scenarios explore genuine interleavings rather than accidental sequential traces
- The layered oracle correctly distinguishes synthesis bugs from API bugs
- The Petri-net guidance prevents precondition violations that plague unconstrained LLM test generation

## Relevance to Our Domain

This methodology bridges formal methods and AI-assisted software engineering. For teams working with concurrent or stateful APIs, it provides a principled way to leverage LLMs for test generation while maintaining the semantic guarantees that formal methods provide. The approach could be adapted beyond Rust to any language with stateful concurrent APIs.

## References

- Paper: https://arxiv.org/abs/2607.21530
- PDF: https://arxiv.org/pdf/2607.21530
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2607.21530

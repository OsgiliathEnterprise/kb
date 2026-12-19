---
title: 'NeuronSoup: Evolving Asynchronous, Shared-Neuron Temporal Graphs without Backpropagation'
diataxis: Explanation
domain: ai-machine-learning
topic: ml-ops
source: arXiv
source_url: https://arxiv.org/abs/2607.15217
date: 2026-07-16
keywords:
- knowledge-base
- ml-ops
- ai-machine-learning
- explanations
---
# NeuronSoup: Evolving Asynchronous, Shared-Neuron Temporal Graphs without Backpropagation

## Overview

NeuronSoup is a neural computation architecture that fundamentally departs from standard deep learning by replacing synchronous layer-by-layer processing with asynchronous, delay-mediated signal propagation through a pool of shared neurons. The entire architecture — topology, weights, delays, and connectivity — is co-evolved using a genetic algorithm operating on a flat real-valued genome. On MNIST digit classification using frozen ResNet18 features as input, the system achieves 85.9% test accuracy with a model that occupies only 115 KB, using 204 active paths through 266 hidden neurons.

## Problem Statement

Standard deep learning architectures share several structural assumptions:

- **Synchronous processing**: All neurons in a layer fire simultaneously, with computation proceeding layer by layer
- **Backpropagation**: Training requires differentiable computation graphs and gradient computation
- **Fixed depth**: Every input traverses the same number of layers
- **No lateral interaction**: Communication between parallel processing pathways must be explicitly engineered

NeuronSoup challenges all four assumptions by proposing an architecture where:
- Signals propagate asynchronously through shared neurons
- Training uses genetic algorithms instead of gradient descent
- Computation depth varies per sample
- Lateral interactions emerge naturally through shared neurons

## Key Contribution

- **Asynchronous shared-neuron architecture**: Hidden neurons are physically shared across processing paths, with interference effects depending on signal polarity and arrival timing
- **Genetic algorithm co-evolution**: A flat real-valued genome of 14,602 genes encodes topology, weights, delays, and connectivity
- **Per-sample adaptive depth**: Each input traverses a variable number of hidden neurons depending on signal propagation
- **Compact model**: 85.9% MNIST accuracy in 115 KB (vs. typical deep learning models in MBs or GBs)
- **Analysis of optimization landscape**: Discussion of why genetic algorithms work for this problem while CMA-ES fails at this scale

## Technical Approach

The architecture consists of:

1. **Input neurons**: Receive continuous-valued signals (frozen ResNet18 features for MNIST)
2. **Hidden neuron pool**: 266 neurons shared across 204 processing paths (156 neurons shared across multiple paths; one neuron participates in 11 distinct paths)
3. **Output neurons**: One per class, receiving signals from the hidden pool
4. **Signal propagation**: Asynchronous, delay-mediated propagation where timing affects computation
5. **Interference**: When two paths share a neuron, the second arrival encounters the accumulated state from the first, producing constructive or destructive interference

The genetic algorithm evolves:
- Network topology (which neurons connect to which)
- Connection weights
- Signal propagation delays
- Overall connectivity patterns

## Results

| Metric | Value |
|--------|-------|
| Test accuracy (MNIST) | 85.9% |
| Hidden neurons | 266 (156 shared) |
| Active paths | 204 |
| Model size | 115 KB |
| Training method | Genetic algorithm, 10,000 generations |
| Genome size | 14,602 real-valued genes |
| Max neuron sharing | 11 paths through a single neuron |

## Relevance to Our Domain

This paper represents a fundamentally different approach to neural computation that could have implications for edge AI, neuromorphic computing, and energy-efficient ML. The 115 KB model size for 85.9% MNIST accuracy is notable for resource-constrained environments. The argument that genetic algorithms are the correct optimization tool for this problem class (and why CMA-ES fails) is relevant to the broader discussion of non-gradient-based optimization methods. The architecture's ability to adapt computation depth per-sample is analogous to early-exit networks but achieved through a different mechanism.

## References

- Paper: https://arxiv.org/abs/2607.15217
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2607.15217

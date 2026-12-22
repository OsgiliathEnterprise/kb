---
title: 'MatMul-free LLMs on Intel Loihi 2: Energy Claims Are Hardware-Specific'
diataxis: Explanation
domain: ai-machine-learning
topic: dl-architectures
source: Developpez
source_url: https://intelligence-artificielle.developpez.com/actu/390327/Des-chercheurs-creent-un-LLM-qui-consomme-96-pourcent-d-energie-en-moins-soit-2-5-W-pour-100-mots-s-Ces-perfs-obtenues-via-une-approche-sans-multiplication-matricielle-dependent-d-une-architecture-materielle/
date: 2026-12-22
keywords:
- knowledge-base
- dl-architectures
- ai-machine-learning
- explanations
---
# MatMul-free LLMs on Intel Loihi 2: Energy Claims Are Hardware-Specific

Researchers described a MatMul-free language model running on Intel's neuromorphic Loihi 2 chip. The approach replaces conventional floating-point matrix multiplication with ternary weights (-1, 0, +1), so inference becomes addition, subtraction, or ignoring inputs. It also replaces standard self-attention with a **MatMul-free Linear Gated Recurrent Unit (MLGRU)** that maintains a running summary instead of recomputing all pairwise token relationships.

![MatMul-free inference on Loihi 2](matmul-free-loihi2.svg)

The reported models ranged from 370 million to 2.7 billion parameters. Structured pruning removed about 90% of neural connections, allowing the 1.3B model to fit on roughly one-tenth as many chips. Loihi 2 activates cores event-driven and keeps memory state local, reducing data movement.

## Do not generalize the headline energy number

The French article cites a **96% lower energy** claim and **2.5 W for 100 words/s**, but also notes that these figures come from a specific operating point: 1,000 tokens at 99.7 tokens/s and 25.1 mJ/token on Loihi 2 compared with a Llama-3.2-1B model on an NVIDIA Jetson Orin Nano. Multiplying the measured throughput and energy per token gives approximately **2.50 W**, so the headline should be read as tokens/s rather than a literal word rate. The underlying research reported about 4.2 W on Loihi 2 at 59.4 tokens/s and 13 W on a prototype FPGA, with at least a 10× energy reduction versus an embedded GPU. The journal version reports a named comparison against INT4 Llama-3.2-1B on a Jetson Orin Nano: **40.3 tokens/s and 549 mJ/token**, versus **99.7 tokens/s and 25.1 mJ/token** for Loihi 2—about **2.47× throughput** and **21.9× lower energy per token** for that pair.

On a conventional GPU optimized for matrix multiplication, the algorithmic advantage can disappear because the hardware is not designed for event-driven ternary arithmetic. The 2.7B model also scored 49.9% average accuracy on six benchmarks versus 50.7% for a comparable conventional Transformer.

## Assessment

This is a hardware–algorithm co-design result, not a portable property of MatMul-free models. Evaluate energy per token, throughput, accuracy, and chip availability together. The headline percentage should not be used for capacity planning without the same workload and hardware baseline.

## References

- [Original Developpez article](https://intelligence-artificielle.developpez.com/actu/390327/Des-chercheurs-creent-un-LLM-qui-consomme-96-pourcent-d-energie-en-moins-soit-2-5-W-pour-100-mots-s-Ces-perfs-obtenues-via-une-approche-sans-multiplication-matricielle-dependent-d-une-architecture-materielle/)
- [Underlying research: arXiv 2406.02528](https://arxiv.org/abs/2406.02528)
- [Journal version: Scalable MatMul-free language modeling on neuromorphic hardware](https://doi.org/10.1038/s43588-026-01089-4)

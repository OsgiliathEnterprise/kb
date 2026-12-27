---
title: 'Neutrino-2: a 26.4B looped reasoning model in 4.80 GB'
diataxis: Explanation
domain: cloud-infrastructure
topic: llm-serving
source: Developpez
source_url: https://intelligence-artificielle.developpez.com/actu/390527/Fermion-Research-lance-Neutrino-2-un-modele-de-raisonnement-de-26-4-milliards-de-parametres-reduit-a-4-8-Go-soit-11-fois-plus-petit-que-ses-poids-en-16-bits/
date: '2026-12-26'
keywords:
- knowledge-base
- llm-serving
- cloud-infrastructure
- explanations
---
# Neutrino-2: a 26.4B looped reasoning model in 4.80 GB

Fermion Research's Neutrino-2 is a compressed version of Thinking Machines Lab's Inkling-2-Mini. The vendor reports a 26.4B-parameter looped architecture with a 4.80 GB server weight file: 10.87× smaller than 52.14 GB of 16-bit weights and 4.07× smaller than the 19.53 GB official release.

## Reported evaluation and runtime claims

Across nine benchmarks and 11,689 prompts, Neutrino-2 averages 86.97 versus 88.01 for the official release, or 98.8% retained accuracy; it matches or exceeds the official release on four of nine suites. These are vendor-reported results, not an independent reproduction.

The runtime adds two memory and speed mechanisms:

- **Fermion-KV:** the vendor reports the full 131,072-token context in 6.3 GB of RAM on a fanless 16 GB Apple M5 MacBook Air, with a 0.85 GB cache.
- **Speculative decoding:** a 131 MB draft head is trained on model-generated reasoning and tool data; the vendor says up to 16 drafted tokens are verified before emission. Reported sustained throughput is 102.1 tokens/s with the head, 44.4 without it, and 17.3 on CPU cores alone. One H100 is reported at 2,073 tokens/s at batch 288.

The official model page gives `pip install -U fermion-research`, `fermion chat neutrino-2`, and `fermion serve neutrino-2` as runtime commands and lists platform-specific weight files and SHA-256 hashes on Hugging Face. The `fermion-research` package metadata separately requires Python 3.10+.

## Why this matters

Looped reasoning networks repeatedly execute part of the network per token, so compression errors can compound across long reasoning chains. Neutrino-2's design keeps native low-bit kernels instead of expanding weights to 16 bits and uses lossless speculative verification. Treat the size, accuracy, and throughput figures as claims to validate on your own hardware and benchmark harness.

## References

- [Developpez: Fermion Research Neutrino-2 announcement](https://intelligence-artificielle.developpez.com/actu/390527/Fermion-Research-lance-Neutrino-2-un-modele-de-raisonnement-de-26-4-milliards-de-parametres-reduit-a-4-8-Go-soit-11-fois-plus-petit-que-ses-poids-en-16-bits/)
- [Fermion Research: Neutrino-2 research post](https://www.fermionresearch.com/research/neutrino-2/)
- [Hugging Face: FermionResearch/Neutrino-2 model card and hashes](https://huggingface.co/FermionResearch/Neutrino-2)
- [PyPI: fermion-research package metadata](https://pypi.org/project/fermion-research/)

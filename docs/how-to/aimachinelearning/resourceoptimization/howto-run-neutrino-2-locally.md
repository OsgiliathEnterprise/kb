---
title: 'Run Neutrino-2 Locally: Compact Looped Reasoning and KV-Cache Tuning'
diataxis: How-to Guide
domain: ai-machine-learning
topic: resource-optimization
source: HackerNews
source_url: https://www.fermionresearch.com/research/neutrino-2/
date: '2026-12-24'
keywords:
- knowledge-base
- resource-optimization
- ai-machine-learning
- how-to
---
# Run Neutrino-2 Locally: Compact Looped Reasoning and KV-Cache Tuning

Neutrino-2 is a 26.4-billion-parameter looped reasoning model based on Inkling-2-Mini. Fermion Research reports a 4.80 GB server checkpoint, **10.87×** smaller than the 52.14 GB 16-bit weights and **4.07×** smaller than the official 19.53 GB release.

All performance and accuracy figures below are vendor-reported. The model card gives the evaluation setup so they can be reproduced rather than treated as independent benchmarks.

## Quickstart

```bash
pip install -U fermion-research
fermion doctor
fermion chat neutrino-2
fermion serve neutrino-2
```

`fermion serve` starts an OpenAI-compatible API at `http://127.0.0.1:8000/v1`.

## Runtime and artifact checks

The model card lists Apple silicon on macOS 26 or later, or an NVIDIA GPU; the server weight file requires `fermion-research` 0.3.1 or later. The CLI downloads the required weights and draft head on first run and checks their SHA-256 hashes. The default context is 32K tokens; use `--ctx 65k` or `--ctx 131k` when more context is needed. The speculative decoding head can be disabled with `--no-spec`.

## Call the local API

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://127.0.0.1:8000/v1",
    api_key="local",
)
r = client.chat.completions.create(
    model="neutrino-2",
    messages=[{"role": "user", "content": "Prove there are infinitely many primes of the form 4k+3."}],
    extra_body={"reasoning_effort": "high"},
)
print(r.choices[0].message.content)
```

## Check the memory budget

On a fanless 16 GB Apple M5 MacBook Air, Fermion reports:

| Configuration | KV cache | Total RAM |
| --- | ---: | ---: |
| Fermion-KV Compact (`--kv compact`) | 0.85 GB | 6.3 GB |
| Fermion-KV Balanced | 1.01 GB | 6.5 GB |
| FP16 cache (`--kv fp16`) | 4.48 GB | 9.9 GB |

The compact mode is reported to hold the full **131,072-token** context in 6.3 GB total RAM, with 6 of 6 needle tests found. Use `--ctx 131k` when that context is required and verify actual memory use with `fermion doctor`.

![Diagram 1 — howto-run-neutrino-2-locally](howto-run-neutrino-2-locally-excalidraw-1.svg)

## Accuracy and license checks

Fermion reports **86.97%** average accuracy versus **88.01%** for the official release across nine benchmarks, or **98.8% retained**, using 11,689 prompts and the same thinking budget and sandbox setup. The weights use the **Fermion Community License 1.1**; the CLI is Apache-2.0. Research, education, and personal use are free; organizations under US$1M in revenue and US$1M in funding raised can use the free tier after one registration. Larger organizations need a commercial license.

## References

- [Fermion Research: Neutrino-2 release and technical details](https://www.fermionresearch.com/research/neutrino-2/)
- [Hugging Face: FermionResearch/Neutrino-2 model card](https://huggingface.co/FermionResearch/Neutrino-2)
- [Fermion documentation](https://www.fermionresearch.com/docs/)
- [Fermion quickstart: runtime defaults and API options](https://www.fermionresearch.com/docs/quickstart/)

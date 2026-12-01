---
title: 'Fully Homomorphic Encrypted LLM Inference: Belfort''s Bel-0 and the E2E-AI
  Trade-off Space'
diataxis: Explanation
domain: security-privacy
topic: llm-privacy
source: Wired Security
source_url: https://www.wired.com/story/bel-zero-end-to-end-encrypted-llm-research-preview/
date: 2026-12-01
keywords:
- knowledge-base
- llm-privacy
- security-privacy
- explanations
---
# Fully Homomorphic Encrypted LLM Inference: Belfort's Bel-0 and the E2E-AI Trade-off Space

## Overview

Cloud LLMs force users to send sensitive prompts to a remote data center where they can be logged, used for training, or handed over to law enforcement. The standard answer for storage/messaging — **end-to-end encryption (E2EE)** — seemed like a dead end for AI because an LLM can only process prompts it can read. On 2026-11-30, Belfort Labs (a spin-off of KU Leuven's Computer Security and Industrial Cryptography group) launched **Bel-0**, a research preview claiming to close that gap: the server takes in an encrypted query, computes an encrypted answer, and returns it — never holding keys that let it decipher either side.

## How FHE Changes the LLM Threat Model

**Fully homomorphic encryption (FHE)** — proven feasible at IBM in 2009 — allows computation *on* ciphertexts. Applied to inference: prompts are encrypted client-side, the model runs entirely on encrypted tensors, and only the client can decrypt the response. By the strict E2EE definition (no unencrypted data ever present on a server), this is the first LLM deployment that qualifies.

Bel-0 runs **Meta's Llama 3.1 8B Instruct** under FHE. The measured costs are severe:

| Metric | Bel-0 (FHE) | Typical cloud LLM |
| --- | --- | --- |
| Run cost | >600× more expensive | baseline |
| Throughput | ~2 words/second (~70× slower) | ~140 words/second |
| First token | ~4.8 s (third-party report) | sub-second |
| Model scale | ~8B parameters, no conversation memory | 100B+ parameters, multi-turn |

In WIRED's testing the model also produced partially or fully incorrect answers at a rate that makes it clearly less capable than current unencrypted models. FHE-compatible inference is a research milestone, not a product yet.

## The Demo's Critical Caveat: One Shared Key

Even Bel-0's *encryption* is only demonstrated, not deployed, in the preview: generating the encryption keys takes about an **hour**, so the public demo uses a **single key stored on Belfort's server and shared by all users** — which means the company *can* decrypt conversations in this deployment. For production use, per-user key generation is the whole point; until that's practical, "don't confess any secrets to it" is the correct operating rule.

## The Practical Privacy Ladder (What Exists Today)

FHE is the top of a spectrum; most users are better served by lower rungs today:

1. **Local models** — data never leaves the machine; bounded by hardware capability.
2. **Zero-data-retention (ZDR) cloud APIs** — contractual deletion, not cryptographic protection; the provider can still read prompts in-flight.
3. **Trusted Execution Environments (TEEs)** — e.g. Confer and Maple: sensitive processing is isolated in a processor enclave the rest of the machine can't access. Functionally comparable to normal LLMs with no server-side surveillance ability. But by strict E2EE definitions TEEs are *not* end-to-end encrypted (plaintext exists inside the enclave), and TEEs have demonstrated vulnerabilities — research such as Georgia Tech/Purdue's **TEE.fail** shows a malicious insider or someone with physical server access can defeat the protections.
4. **FHE** — strongest guarantee, currently ~600× cost and ~70× latency penalty.

## Roadmap

Belfort's stated plan: (1) "surgical changes" to Llama 3.1 to make it more FHE-compatible; (2) custom chips optimized for FHE computation rather than general-purpose GPUs; (3) by **2029**, a cloud model that beats locally hosted AI on efficiency *with* full privacy — betting that total cost of ownership of encrypted cloud beats buying your own GPU fleet. Cryptographer Matthew Green (Johns Hopkins) frames it as orders-of-magnitude progress over prior state of the art and "a third approach" worth pursuing alongside TEEs and local models.

## Key Takeaways

1. FHE makes true E2EE LLM inference possible in principle — the server cryptographically cannot read prompts or answers when per-user keys are used.
2. The current cost/latency envelope (>600× cost, ~70× slower) confines it to high-value confidentiality use cases, not general chat.
3. A shared-key demo is *not* E2EE — key management is the difference between the guarantee and its demonstration.
4. For most deployments today, TEE-backed or local inference remains the practical privacy choice; FHE is the long-horizon option.

![Privacy ladder for LLM inference diagram](explanation-fhe-encrypted-llm-inference-belfort-bel0.svg)

## References

- [An Actual End-to-End Encrypted AI Chatbot Has Arrived—Sort Of (WIRED, source article)](https://www.wired.com/story/bel-zero-end-to-end-encrypted-llm-research-preview/)
- [TEE.fail — Georgia Tech / Purdue TEE vulnerability research](https://tee.fail/)

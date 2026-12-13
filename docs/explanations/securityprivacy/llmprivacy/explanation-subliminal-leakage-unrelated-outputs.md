---
title: LLMs Leak Secrets Through Unrelated Outputs
diataxis: Explanation
domain: security-privacy
topic: llm-privacy
source: 'arXiv: LLMs Leak Secrets Through Unrelated Outputs (arXiv:2611.41785)'
source_url: https://arxiv.org/abs/2611.41785
date: 2026-12-01
keywords:
- knowledge-base
- llm-privacy
- security-privacy
- explanations
---
# LLMs Leak Secrets Through Unrelated Outputs

## Overview
This paper documents a statistical leakage channel it calls **subliminal leakage**: secrets held in a model's context (e.g., a system prompt) perturb the probability distribution over *unrelated* outputs, so an adversary who can query the model — and, for open-weight models, evaluate teacher-forced log-likelihoods locally — can recover those secrets from responses that never repeat or imply them. A single generated output of random integers was enough to identify which of five conditions (four 4-digit PINs plus a no-password control) was active in Qwen3-8B's system prompt, with 77.2% accuracy against 20% chance.

## Problem Statement
Privacy defenses for LLMs generally assume a confidentiality boundary: as long as a response does not repeat or imply confidential context, the secret is safe. The paper shows this assumption fails at the statistical level — a secret in context changes token probabilities even on tasks the user did not ask about, leaving an inference-time channel that lexical filters and secrecy instructions do not close.

## Key Contribution
- **Identification of the channel**: teacher-forced log-likelihood ranking of candidate secrets against observed outputs (open-weight setting) recovers which secret was in context, using only outputs from unrelated tasks.
- **Single-output identification**: with a 4-digit PIN placed in Qwen3-8B's system prompt alongside a secrecy instruction, the model asked to list random integers produced one output that identified the active condition among four PINs and a no-password control at **77.2% accuracy (chance: 20%)**; after removing exact matches, permutations, and Hamming-distance-1 neighbors, accuracy stayed above 73%.
- **Multi-output recovery**: roughly 20 strictly filtered outputs recovered **24 of 50 held-out PINs exactly** from 10,000 candidates (chance: 0.01%) and placed **36 of 50 (72%) in the top-5**.
- **Generalization across models**: same-model detection reached 68.6% on Qwen3-8B, 59.1% on Phi-3.5-Mini, and 44.3% on OLMo-2-7B, against a 14.3% baseline; leakage persisted at 44.0% (chance: 20%) even when the prompt warned the model it would undergo a leakage audit.
- **Mechanism**: hidden-state probes show PIN digits remain linearly decodable during generation — the statistical channel survives in stochastic outputs despite lexical filters and secrecy instructions.

## Technical Approach
The attack requires no model modification. The adversary (i) fixes a candidate set of plausible secrets, (ii) requests an output from a task unrelated to the secret (here: a list of random integers), and (iii) scores each candidate by the teacher-forced log-likelihood of that observed output under the victim model conditioned on the candidate being in context. The candidate with the highest likelihood is the inferred secret. Because the scoring runs locally against an open-weight copy, the victim deployment itself only ever sees an innocuous request — no probing prompt touches it.

## Results
- One output: 77.2% condition identification accuracy (chance 20%), robust to near-duplicate filtering (>73%).
- ~20 filtered outputs: 48% exact recovery from a 10,000-candidate space (chance 0.01%); 72% top-5 placement on held-out PINs.
- Cross-model: Qwen3-8B 68.6%, Phi-3.5-Mini 59.1%, OLMo-2-7B 44.3% vs 14.3% baseline; audit-warning in the prompt did not close the channel (44.0%).
- Probe results: PIN digits linearly decodable from hidden states during generation, indicating the information is represented and used, not merely lexically echoed.

## Relevance to Our Domain
This is a third distinct leakage class for our llm-privacy coverage, alongside lexical/behavioral channels documented in related notes (e.g., numeric disguise leakage across linked prompts, synthesis smuggling). The operational implication: for multi-tenant serving on open-weight models, output-level monitoring and system-prompt secrecy instructions are insufficient — the channel is statistical, so defenses must operate at the logit/probe level or rely on architectural isolation (separate model instances per tenant secret). It also reframes "the response never mentioned the secret" from a guarantee into a non-guarantee.

## References
- Paper: https://arxiv.org/abs/2611.41785
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.41785

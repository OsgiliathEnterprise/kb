---
title: 'Guard: Robust Detection of Hardcoded Secrets in Ansible Playbooks'
diataxis: How-to Guide
domain: security-privacy
topic: cloud-devsecops
source: 'arXiv: Guard: Robust Detection of Hardcoded Secrets in Ansible Playbooks
  (arXiv:2612.03789)'
source_url: https://arxiv.org/abs/2612.03789
date: 2026-12-03
keywords:
- knowledge-base
- cloud-devsecops
- security-privacy
- how-to
---
# Guard: Robust Detection of Hardcoded Secrets in Ansible Playbooks

## Overview
Infrastructure-as-code means entire fleets are defined in playbook files — and hardcoded secrets inside those files are a classic, still-widespread leak vector. GUARD (Grella, Jonker, Continella, Mariot) is a learned classifier that detects hardcoded secrets in Ansible playbooks using **only the key names** present in the file — no values, no module metadata. Its distinguishing property: it has no fixed vocabulary, so it still flags secret keys whose tokens never appeared in its training data. Against GLITCH (the state-of-the-art regex-based Ansible detector) and three zero-shot LLMs (Sonnet 4.6, Fable 5, Mistral 7B), GUARD matches the frontier LLMs on recall while running locally with deterministic output and negligible inference cost — and it degrades gracefully when keyword coverage is stripped away.

## Problem Statement
Existing IaC secret detectors fall into two camps, both fragile:
1. **Rule-based** (e.g., GLITCH): match configuration keys against hand-curated keyword lists. Coverage decays as vendors rename keys; the ablation below shows detection collapses entirely once the list is exhausted.
2. **Learned models on module-level metadata**: they classify by which Ansible *module* a task uses, not by the configuration as written — missing secrets expressed through unusual or new key names.

## Key Contribution
- A classifier conditioned **only on key names** in playbook files — vocabulary-free: it generalizes to variants of known secret keys and flags keys whose tokens were absent from training.
- Head-to-head evaluation against GLITCH and three zero-shot LLMs, plus a controlled ablation that incrementally strips GLITCH's keyword list.
- A local, deterministic detector with recall parity to frontier commercial LLMs — no sensitive IaC content leaves the machine.

## Technical Approach
GUARD is trained on key-name distributions of known secret configurations in Ansible playbooks. At inference time it scores the keys present in a file; because the signal is the *name* rather than a regex match, unseen-but-similar key names still score as secrets. The ablation protocol is instructive: take GLITCH's keyword list and remove keywords one batch at a time, re-measuring both detectors. When the list is exhausted, GLITCH's F1 falls from 0.662 to **0.000**; GUARD, retrained on only the remaining key names, retains an F1 of **0.287** with precision confined to [0.783, 0.868] — i.e., losing keyword coverage costs recall, not reliability.

## Results
- **F1 / precision**: Sonnet 4.6 and Fable 5 significantly outperform GUARD; GUARD significantly outperforms GLITCH and Mistral 7B.
- **Recall**: GUARD is statistically indistinguishable from Sonnet 4.6 and Fable 5 — frontier-LLM recall at negligible inference cost, fully deterministic predictions, zero third-party data transmission.
- **Robustness ablation**: GLITCH F1 0.662 → 0.000 as its vocabulary is exhausted; GUARD retrained on the residue holds F1 0.287 with precision in [0.783, 0.868].

## Relevance to Our Domain
For any team running Ansible/Terraform-style IaC (ours included), this gives a concrete pattern for secret scanning that doesn't trade data to an LLM API: a small local key-name classifier with deterministic output is recall-competitive with frontier models and — unlike regex lists — survives vendor key renames. The ablation methodology (strip the keyword list, measure collapse) is a useful template for auditing *any* rule-based scanner in our CI. It complements our SAST-alerts reference on GitHub Security Actions: GUARD covers the IaC layer those tools often under-cover. Related: [[reference-github-security-actions-sast-alerts]], [[howto-secure-cloud-apis-api-gateway-rogue-api-testing]].

## References
- Paper: https://arxiv.org/abs/2612.03789 (Grella, Jonker, Continella, Mariot — 25 pages)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.03789

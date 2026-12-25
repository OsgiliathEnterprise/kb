---
title: 'BabelTox: A Multilingual Benchmark of Tool-Poisoning Defenses and Where They
  Fail'
diataxis: Explanation
domain: security-privacy
topic: supply-chain
source: 'arXiv: BabelTox: A Multilingual Benchmark of Tool-Poisoning Defenses and
  Where They Fail (arXiv:2612.39352)'
source_url: https://arxiv.org/abs/2612.39352
date: 2026-12-23
keywords:
- knowledge-base
- supply-chain
- security-privacy
- explanations
---
# BabelTox — Tool Poisoning in Multilingual Agent Configurations

## Overview
BabelTox evaluates whether tool descriptions can carry different instructions depending on the language or encoding used. The benchmark combines a poisoned corpus, an agent harness, and a defense procedure. Its central finding is that a checker can inspect a normalized translation while the agent still follows the original description, creating a representation mismatch that English-only evaluation misses.

## Problem Statement
Tool descriptions are part of the agent's supply chain: a malicious change can alter which tools are called and how their arguments are formed. If validation and execution receive different text representations, a defense may appear effective when the agent remains exposed.

## Key Contribution
- A multilingual and code-mixed poisoning benchmark covering six languages and 26 agent models.
- A normalization-based defense procedure that checks translated text while execution uses the agent's original text.
- A corpus and harness for comparing mitigation strategies across model families.

## Technical Approach
The evaluation follows a published tool description through normalization, the checker, and finally the agent's actions. Defenses are tested on the original text, the translated text, or both. Additional variants use summarization, redaction, explicit instruction tags, and translation engines instructed to ignore embedded commands.

## Results
- With an added poisoned note, key tokens disappear from **29 of 30** translations in a stress case; without the note, they disappear from **0 of 30**.
- The benchmark includes **96 English/Hindi translations** derived from 16 frozen seeds.
- Attacks remain effective with summarization, redaction, and explicit tags across six model families.
- In four of five seeds, the outcome depends more on the defense class than on the language.
- Code mixing has no consistent effect, and checking both texts recovers many but not all attacks.

## Relevance to Our Domain
A defense must verify the same instruction text that the agent will use. Multilingual normalization should therefore be treated as an attack surface, and evaluations should inspect downstream tool arguments rather than relying only on checker output.

## References
- Paper: https://arxiv.org/abs/2612.39352
- Artifacts: https://github.com/ARAVIND281/babeltox
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.39352

## Grounding note
Checked on 2026-12-25 against the arXiv API and abstract. The artifact link was corrected to the repository named in the paper; the frontmatter title and submission date were normalized to the official record.

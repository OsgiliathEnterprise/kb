---
title: AdapTax — Building an Indirect Prompt Injection Defense by Growing an Attack
  Taxonomy
diataxis: How-to Guide
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: AdapTax — Building an Indirect Prompt Injection Defense by Growing
  an Attack Taxonomy (arXiv:2612.23993)'
source_url: https://arxiv.org/abs/2612.23993
date: 2026-12-16
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- how-to
---
# AdapTax — Building an Indirect Prompt Injection Defense by Growing an Attack Taxonomy

## Overview
Agents that call external tools and reason over tool outputs are exposed to indirect prompt injection (IPI): malicious instructions embedded in tool results that steer the agent toward the attacker's goal. AdapTax (AAAI-27) turns automated red teaming into a *defense construction loop*: instead of just finding vulnerabilities, it accumulates discovered attack mechanisms into an interpretable taxonomy and synthesizes a deployable system-prompt defense from the full taxonomy. It is training-free, so it can be applied to any hosted model.

## Problem Statement
Existing IPI defenses degrade under adaptive attackers, and automated red teaming has two failure modes: (1) naive generators collapse onto a narrow set of already-found tactics rather than exploring genuinely distinct mechanisms, and (2) discovered attacks are only used to *expose* weaknesses, never converted into a hardened defense. The gap is a loop that explores diverse mechanisms and feeds them back into defense synthesis.

## Key Contribution
- **AdapTax**: an offline defense-optimization framework that maintains a living taxonomy recording, per attack family, the mechanism and a defense guide.
- **Novelty-seeking attack generator**: at each cycle the generator explicitly searches for mechanisms *absent* from the current taxonomy, keeping exploration from collapsing.
- **Defense synthesis from the taxonomy**: candidate defense prompts are generated from the complete taxonomy and scored on an evaluation set containing one exemplar per accumulated family.

## How-To (Procedure)
1. Pick one representative agent environment (tasks + tool outputs an IPI can flow through).
2. Run the attack generator to produce candidate injection payloads; select the candidate whose mechanism is least represented in the current taxonomy.
3. Add the new attack family to the taxonomy: mechanism description + defense guide entry.
4. Repeat the generate → add cycle; ablations show family accumulation, the iterative loop, and pre-success inclusion of novel mechanisms each contribute independently.
5. Synthesize several candidate defense prompts from the *whole* taxonomy.
6. Score candidates on an evaluation set with one exemplar from every accumulated family; deploy the top-scoring defense prompt.
7. Validate transfer: AdapTax was built on a single environment yet generalized to unseen tasks and injection goals across three independent constructions, giving the best security/utility balance under both adaptive and fixed attacks.

## Results
Across three independent taxonomy constructions, AdapTax achieved the best security–utility trade-off among evaluated defenses on environments it had never seen, beating defenses trained on naive (collapsing) red teaming. The paper is AAAI-27 accepted; 14 pages.

## Relevance to Our Domain
Complements our IPI benchmark notes (INFUSE, PIAtlas): those classify the attack space, AdapTax closes the loop from classification to deployable mitigation. For agent platforms built on MCP-style tool layers, the "taxonomy as an artifact that records mechanisms + defense guides" pattern is directly reusable in CI red-teaming pipelines.

## References
- Paper: https://arxiv.org/abs/2612.23993
- Related: AgentVigil (black-box IPI red teaming) https://arxiv.org/abs/2505.05849 ; IPI-defense SoK https://arxiv.org/abs/2511.15203
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.23993

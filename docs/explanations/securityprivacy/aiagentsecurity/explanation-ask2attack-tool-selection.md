---
title: Ask2Attack — manipulating LLM tool selection through self-reported preferences
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: arXiv
source_url: https://arxiv.org/abs/2612.40575
date: 2026-12-24
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Ask2Attack: Manipulating LLM Tool Selection through Self-Reported Preferences

## Overview
Ask2Attack is a framework for steering an LLM's choice among functionally equivalent tools by editing their descriptions. Instead of applying fixed rewrite rules or running selection trials for every description, it uses the target model's self-reported preferences to guide neutral, faithful rewrites. The paper frames this as a security problem in tool-description integrity.

## Problem Statement
When several tools provide equivalent functionality, an LLM relies heavily on their textual descriptions. Small wording changes can therefore alter tool selection. Existing attacks either ignore the target model or require iterative selection trials for each tool description, which makes them expensive and less adaptable.

## Key Contribution
- Elicits the target model's self-reported preferences to guide description rewrites.
- Distills those preferences into reusable writing guidelines.
- Grounds each rewrite in verifiable specification facts and valid usage examples so that descriptions remain faithful and neutral.
- Avoids per-tool selection trials and compares attack success with detection evasion.

## Technical Approach
The method treats tool selection as sensitive to description wording and uses model-reported preferences as guidance for neutral edits. It then checks the edited descriptions against specification facts and valid examples. The security implication is that apparently equivalent tool documentation can still influence which capability an agent uses; defenses should therefore consider description integrity and selection behavior, not only explicit injected instructions.

This note intentionally summarizes the attack at a conceptual level and does not provide an operational exploitation recipe.

## Results
Across three benchmarks and six LLMs, the paper reports a 72.8% attack success rate against the original descriptions, mean detector alerts of 1.7%, and 5.8× fewer calls than feedback optimization. Across 19 baselines, Ask2Attack lies on the Pareto frontier of attack success and detection evasion.

These figures come from the authors' benchmarks and detector setup; they are not a universal measurement for every tool ecosystem.

## Relevance to Our Domain
Ask2Attack extends agent security beyond prompt injection in content: it shows that the documentation used to choose tools can itself be an attack surface. It motivates evaluation of neutral description edits, selection outcomes, and detector behavior when functionally equivalent tools are exposed to an agent.

## Evaluation details and threat model

- The evaluation draws query–tool pairs from BFCL v4, ToolACE, and ToolBench. Table 1 pools 768 evaluations per dataset and 384 per model, for 2,304 overall; ASR is reported by dataset and model.
- The threat model edits only the target tool's self-reported description/preferences while schema and implementation remain fixed. This isolates description-level manipulation from changes to tool capabilities.
- With two tools versus five candidates, Ask2Attack ASR rises from 72.8% to 81.8% (+9.0 points), compared with 12.3% for the unedited control. Results are benchmark-specific and should not be read as a universal production attack rate.

## References
- Full text: https://arxiv.org/html/2612.40575v1
- Paper: https://arxiv.org/abs/2612.40575
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.40575?fields=title,citationCount,year (citationCount reported as 0)

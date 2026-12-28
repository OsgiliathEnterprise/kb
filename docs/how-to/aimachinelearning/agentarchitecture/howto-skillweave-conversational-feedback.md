---
title: SkillWeave — learning agent expertise from conversational feedback
diataxis: How-to Guide
domain: ai-machine-learning
topic: agent-architecture
source: arXiv
source_url: https://arxiv.org/abs/2612.41207
date: 2026-12-24
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- how-to
---
# Evolving Agent Expertise from Conversational Feedback — SkillWeave

## Overview
SkillWeave learns from deployed agents' interaction logs without requiring a success oracle or parameter updates. It jointly evolves three artifacts: a skill library, an evidence-grounded knowledge base, and explicit conditions for when each skill applies. This addresses a gap between fact-oriented memory systems and skill-evolution methods that do not retain the underlying evidence or applicability constraints.

## Problem Statement
User feedback is a weak and mixed learning signal. It is free-form, covers only part of a task, and may concern a faulty procedure, a missing fact, or inappropriate use of a skill. A reusable lesson therefore emerges only by aggregating many remarks. Keeping facts alone does not produce procedures, while keeping procedures alone loses evidence and the conditions under which a skill should not be used.

## Key Contribution
- Learns from feedback logs alone, with no success oracle and no model-parameter updates.
- Maintains a skill library, an evidence-grounded knowledge base, and per-skill applicability conditions together.
- Processes logs in batches and revises knowledge and skills by task topic.
- Evaluates across legal, academic, and open-domain user-feedback benchmarks and three backbone LLMs.

## Technical Approach and Procedure
1. Collect interaction logs containing the agent's actions and the user's free-form feedback.
2. For each batch, extract facts that are missing from the current knowledge base.
3. Group the logs into task topics.
4. Create or revise one skill per topic, grounding it in the extracted evidence and recording the conditions that govern its use.
5. Evaluate the resulting knowledge base and skill library against memory and skill-evolution baselines, including long-document tasks.

The abstract describes this conceptual pipeline but does not specify all hyperparameters or a complete reproduction recipe. Source code is available at https://github.com/bebr2/SkillWeave.

## Results
The paper reports that SkillWeave outperforms up to eight memory and skill-evolution baselines across three backbone LLMs on the user-feedback benchmarks. It also remains competitive on long-document tasks. The abstract does not provide a single aggregate score, so these claims should be interpreted within the authors' benchmark setup rather than as a universal guarantee.

## Relevance to Our Domain
SkillWeave is relevant to agent architecture because it treats expertise as a managed combination of facts, procedures, and applicability conditions. It complements existing work on persistent agent memory and skill evolution by explicitly preserving evidence and constraints on when a skill is inappropriate.

## Full-text implementation details

- Skill state persists across batches: cluster assignments, topic memberships, the skill library, and evidence-grounded knowledge entries carry forward; skills are rewritten from accumulated cases.
- Retrieval uses progressive disclosure: a short catalog with “Avoid when” summaries is shown first, and full methodology bodies load only for expanded skills. Negative triggers are soft model guidance, not hard word-overlap filters; the paper reports a large ablation penalty for the hard filter.
- Knowledge entries must be backed by reference-corpus evidence. Incremental clustering uses Ward hierarchical clustering with a cosine-similarity-derived distance threshold and nearest-centroid assignment for later batches.
- The code setup uses Elasticsearch BM25 retrieval, batch size 50, top-k 5, and a 64-skill cap; these are repository configuration choices, not universal recommendations.

## References
- Full text: https://arxiv.org/html/2612.41207v1
- Paper: https://arxiv.org/abs/2612.41207
- Code: https://github.com/bebr2/SkillWeave
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41207?fields=title,citationCount,year (citation count unavailable; HTTP 429)

---
title: 'PrivRepair: Defending LLM Agents against Privacy Leakage in Multi-Skill Workflows
  via Task-Aware Bidirectional Tracing and Repair'
diataxis: How-to Guide
domain: security-privacy
topic: llm-privacy
source: 'arXiv: PrivRepair: Defending LLM Agents against Privacy Leakage in Multi-Skill
  Workflows via Task-Aware Bidirectional Tracing and Repair (arXiv:2612.44616)'
source_url: https://arxiv.org/abs/2612.44616
date: 2026-12-28
keywords:
- knowledge-base
- llm-privacy
- security-privacy
- how-to
---
# PrivRepair: Defending LLM Agents against Privacy Leakage in Multi-Skill Workflows via Task-Aware Bidirectional Tracing and Repair

## Overview
PrivRepair is a runtime privacy defense for workflows that combine multiple agent skills. It infers what may be disclosed for each purpose and recipient, traces possible disclosure paths, and repairs outputs so that restricted fields are removed without losing required task content.

## Problem Statement
Intermediate outputs often contain both useful findings and sensitive records. Step-by-step user authorization may not specify which parts may be shared with a later recipient or skill, creating cross-skill authorization ambiguity. Permissive checks can miss sensitive attachments, while strict controls can block legitimate work.

## Key Contribution
- Infers task requirements and permitted disclosures from the full task history.
- Combines backward tracing from the current operation with forward tracing from restricted fields.
- Recommends changes to output fields or script settings along identified paths.
- Regenerates and checks both privacy and task completion.

## Technical Approach and Procedure
1. Reconstruct the task context and infer requirements and disclosure permissions for each purpose and recipient.
2. Trace dependencies backward from the current operation and forward from fields subject to restriction.
3. Identify output fields or script settings that could create a disclosure path.
4. Modify those fields or settings and regenerate the output.
5. Verify that restricted fields are absent and that content required by the task remains.

## Results
On SkillRelay and CompoSkill with Qwen3.8-Flash in OpenClaw, the authors report mean confirmed leakage falling from 59.90% to 1.04%, while mean safe task success rose from 39.32% to 91.93%.

## Relevance to Our Domain
PrivRepair offers a concrete runtime pattern for privacy in multi-skill agents: reason about purpose and recipient, trace data dependencies, and repair rather than merely block. It complements notes on agent authorization and data leakage by addressing field-level disclosure in generated artifacts.

## References
- Paper: https://arxiv.org/abs/2612.44616
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.44616

## Grounding
Checked on 2026-12-29 against the arXiv abstract page and API record. This is an original synthesis based on the abstract. Citation-impact lookup was unavailable, and targeted related-work web searches returned no usable results.

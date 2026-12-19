---
title: Skill or Threat? Risks and Scanner Gaps in the Large Language Model Skill Ecosystem
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: 'arXiv: Skill or Threat? Risks and Scanner Gaps in the Large Language Model
  Skill Ecosystem (arXiv:2611.36948)'
source_url: https://arxiv.org/abs/2611.36948
date: 2026-11-30
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Skill or Threat? Risks and Scanner Gaps in the Large Language Model Skill Ecosystem

## Overview

A cross-scanner study of the LLM **agent skill** ecosystem (installable skills for coding/assistant agents). It synthesizes threat classifications from **34 academic papers and 15 industry reports, standards, and frameworks** — plus benchmark labels, scanner categories, and rules — into a single taxonomy organized by **Source, Mechanism, and Target**, then measures how much of the same ecosystem different public scanners actually see. (arXiv:2611.36948, cs.CR, 27 Nov 2026.)

## The Taxonomy (reference structure)

Every threat description is decomposed on three axes:

| Axis | Question it answers |
|------|---------------------|
| **Source** | Where does the threat originate (skill code, prompt content, external dependency, marketplace metadata…)? |
| **Mechanism** | How does it operate (code execution, data exfiltration, credential access, instruction override…)? |
| **Target** | What does it affect (local files, secrets, other agents, remote services…)? |

Purpose: to distinguish *different descriptions of the same operation* (two scanners reporting one behavior in different words) from *genuinely additional risks* — and to provide a common basis for combining reports across scanners.

## Corpus and Method

- **Marketplace side**: public reports from **4 scanners** compared over **386 marketplace skills**.
- **Malicious side**: **350 skills labeled malicious by MalSkillBench** scanned with **3 open-source scanners**; reports compared on the **317 skills covered by all three**.

## Coverage Statistics (each Skill×Mechanism pair counted once)

| Metric | Value |
|--------|-------|
| Marketplace pairs appearing in only ONE scanner's reports | **79.9%** |
| Malicious-skill pairs appearing in only ONE scanner's reports | **82.4%** |
| Analyzed malicious skills with ≥ 2 mechanisms | **85.5%** |
| Analyzed malicious skills with ≥ 2 targets | **53.3%** |

## Gap Findings

- Native scanner categories **often omit threat information or overlap in scope** — two scanners' reports for the same skill are not directly comparable without a common taxonomy.
- The ~80% single-scanner coverage means: **a clean report from one scanner is nearly uninformative about what the others see.** Multi-mechanism and multi-target malicious skills (the majority) cannot be characterized by any single scanner's category set.

## Relevance to Our Domain

- Extends our agent-skills security thread (SkillCFI control-flow integrity, "When Agent Skills Go Stale", energy-smell repair) with the *measurement* layer: how well does the scanning ecosystem actually cover skills?
- Operational rule for skill adoption pipelines: require **multiple scanners** and reconcile findings on the Source/Mechanism/Target axes before treating a skill as clean; track (skill, mechanism) pairs, not scanner verdicts.
- The taxonomy itself is reusable reference material for any skill-marketplace governance or supply-chain review process.

## References

- Paper: https://arxiv.org/abs/2611.36948
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.36948
- Related KB notes: [SkillCFI: Control-Flow Integrity for Agent Skills](explanation-skillcfi-control-flow-integrity-agent-skills.md), [When Agent Skills Go Stale](../../aimachinelearning/agentarchitecture/explanation-agent-skills-go-stale.md)

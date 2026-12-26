---
title: 'Same Stale Fact, Different Carrier: Where Outdated Repository Context Misleads
  Coding Agents'
diataxis: Explanation
domain: software-engineering
topic: ai-assisted-dev
source: arXiv
source_url: https://arxiv.org/abs/2612.33355
date: 2026-12-20
keywords:
- knowledge-base
- ai-assisted-dev
- software-engineering
- explanations
---
# Same Stale Fact, Different Carrier: Where Outdated Repository Context Misleads Coding Agents

## Overview
This controlled study moves the same stale sentence between an AGENTS.md instruction file, README, docstrings, and inline comments to see where outdated repository context influences coding agents. It covers 24 bug-fix tasks from eight Python repositories, three Claude models in one harness, accurate-note and no-note controls, and 1,608 runs.

## Problem Statement
Repository prose can fall out of date even when the code is correct. A stale instruction may then be treated as authoritative by an agent and appear in its patch. The study also distinguishes the carrier's position in the harness from the file's authority: in this harness, AGENTS.md is loaded into the system prompt, while comments appear in tool output.

## Key Contribution
- Holds one stale sentence constant per task while moving it across four carriers.
- Uses a planned primary test for stale values in final patches and a secondary outcome for detected stale influence.
- Reports carrier-specific effects, multiplicity-corrected analysis, and exploratory results for silent drift.
- Releases code and data at https://github.com/rayaan2003/stale-context-carriers.

## Technical Approach
The primary outcome is whether the stale value reaches the final patch. The secondary outcome counts either that event or a detected search for the stale name. The analysis plan was fixed before the runs. Exploratory analysis separates silent drift, such as a changed exception type, warning class, or naming rule, from other tasks.

## Results
- The planned primary AGENTS.md-versus-comment contrast was not significant: +12.5 percentage points, 95% CI 0 to 25, p = 0.25. The effect was confined to three of 24 tasks, where it occurred in every replicate.
- On the secondary outcome, AGENTS.md exceeded inline comments by 33 points on Haiku 5.5 and 38 points on Sonnet 5.5. The Sonnet contrast survived multiplicity correction with adjusted p = 0.015; the Haiku contrast was borderline at 0.029 before a scoring fix and 0.059 afterward.
- A stale comment appeared in tool output in more than 94% of runs.
- Every patch containing the stale value came from a silent-drift task. Of 39 such patches, 25 failed upstream tests, and all 25 passed after replacing only the stale token.
- The README was opened in at most 12.5% of runs, so that carrier was effectively untested.
- A one-sentence trust-the-code instruction produced no reduction, and the small arms provided no evidence that a larger model is more robust.

## Study scope and reproducibility
- The study used 24 bug-fix tasks from eight Python repositories, three Claude models in one harness, and 1,608 completed runs at a reported API cost of $43.33.
- Ten tasks had silent drift; the 39 patches containing the stale value came from five of the 24 tasks, all silent-drift tasks.
- The analysis plan was written before the full-study runs but was not deposited in an external registry, so the paper correctly calls it prospectively specified rather than externally preregistered.
- Exact permutation p values replaced the initial Monte Carlo implementation; the scoring fix changed two label patterns, and both original and corrected analyses are released.

## Relevance to Our Domain
This is a reference for maintaining agent instruction files and for interpreting coding-agent evaluations. It shows why a stale fact can be especially damaging when it silently changes behavior, and why results must be reported with the harness's context-delivery mechanism rather than generalized to every repository file.

## References
- Paper: https://arxiv.org/abs/2612.33355
- HTML: https://arxiv.org/html/2612.33355
- Code and data: https://github.com/rayaan2003/stale-context-carriers
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.33355

## Grounding
Checked on 2026-12-26 against the arXiv full HTML and the public code/data repository, including the study scope, analysis-plan caveat, scoring fix, and released reproduction materials. Earlier abstract-only grounding was upgraded to full-text verification.

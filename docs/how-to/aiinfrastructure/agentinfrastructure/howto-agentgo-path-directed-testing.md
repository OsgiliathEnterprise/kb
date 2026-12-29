---
title: Where Should This Agent Go? Path-Directed Testing for LLM Agent Execution
diataxis: How-to Guide
domain: ai-infrastructure
topic: agent-infrastructure
source: 'arXiv: Where Should This Agent Go? Path-Directed Testing for LLM Agent Execution
  (arXiv:2612.44623)'
source_url: https://arxiv.org/abs/2612.44623
date: 2026-12-28
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- how-to
---
# Where Should This Agent Go? Path-Directed Testing for LLM Agent Execution

## Overview
AgentGo tests whether an LLM agent follows a specific conditional path through a workflow, rather than judging only the final answer. It combines an agent control-flow graph, solver-generated test prompts, trace alignment, and a three-judge evaluation oracle.

## Problem Statement
Enterprises often govern agents with skills, system prompts, and standard operating procedures written in natural language. Those directives do not directly provide executable path tests, and a trace alone does not settle whether the agent followed the intended branches or merely produced a plausible output.

## Key Contribution
- Compiles agent directives into an agent control-flow graph (ACFG).
- Represents a target path as an ordered sequence of branch decisions.
- Uses Z3 to synthesize a concrete prompt for a selected path.
- Aligns execution traces with the full ACFG and separates several failure categories with a three-judge oracle.

## Technical Approach and Procedure
1. Compile the workflow and its natural-language directives into an ACFG.
2. Select a target path and express it as ordered branch decisions and guards.
3. Solve the joint guards with Z3 to produce a user prompt that should drive execution along that path.
4. Run the agent and passively align its trace with the ACFG.
5. Use the alignment-assisted three-judge oracle to distinguish a pass from path deviations, execution violations, generation problems, and environment limits.

## Results
Across 269 directives and 4,808 runs on two harnesses and four LLMs, the authors report macro target yield increasing from 58.0% to 88.2% (reported as +30.2%), 2.07 times more uncovered agent faults, and 727 fault runs. They also report that 56.5% of execution violations occurred along aligned paths.

## Relevance to Our Domain
AgentGo provides a concrete procedure for path-level verification of directive-following agents. It is relevant when a final score is insufficient and operators need evidence about branch adherence, rule compliance, and the cause of a failed run.

## References
- Paper: https://arxiv.org/abs/2612.44623
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.44623

## Grounding
Checked on 2026-12-29 against the arXiv abstract page and API record. This is an original synthesis; no full-text reproduction was attempted. Citation-impact lookup was unavailable, and targeted related-work web searches returned no usable results.

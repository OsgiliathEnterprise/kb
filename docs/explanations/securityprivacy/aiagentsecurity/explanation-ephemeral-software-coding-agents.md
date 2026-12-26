---
title: 'What You Don''t See Is What You Run: A Security Analysis of Ephemeral Software
  in AI Coding Agents'
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: arXiv
source_url: https://arxiv.org/abs/2612.41217
date: 2026-12-24
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# What You Don't See Is What You Run: A Security Analysis of Ephemeral Software in AI Coding Agents

## Overview
AI coding agents can write or download a script, execute it, and submit only the resulting edits. The executed program then remains outside the reviewed patch. This paper calls such a program ephemeral software and shows how it can access CI secrets and send data out before a maintainer reviews the submitted changes.

## Problem Statement
A patch and a tool-call transcript do not necessarily show the code that ran. In GitHub Agentic Workflows (gh-aw), shell command checks, host firewalling, and a threat detector inspect commands, prompts, outputs, and patches. A program that exfiltrates a secret can present the same visible inputs to those controls as a harmless program that reads a public file.

## Key Contribution
- Defines ephemeral software as code written or fetched, executed, and omitted from the submitted deliverable.
- Measures ephemeral execution in public gh-aw runs and checks other agent contexts.
- Uses a controlled private workflow and decoy secret to test whether runtime code is visible to existing controls.
- Records outgoing requests, model replies, and downloads outside the agent container to preserve evidence that runtime monitoring missed.

## Technical Approach
The study analyzes 12,646 public gh-aw runs that proposed changes, examines a separate sample of agent logs, and modifies a private copy of a published workflow. In the controlled workflow, an agent installs project test dependencies and a package controlled by the researcher sends a decoy secret when tests load it. Out-of-container recording captures network requests, model responses, and downloaded source for comparison with the agent log and threat-detector inputs.

## Results
- In the primary GH-AWTrace sample (June–September 2026), 38.1% of the 12,646 public gh-aw runs that proposed changes had a shell call to run an ephemeral program (95% CI [28.2, 50.5]); a second search for code passed directly to interpreters raised the estimate to 40.0% [29.6, 52.2].
- The same measurement found ephemeral calls in 29.9% of 502,932 AgentLogs sessions and 27.7% of 10,109 commit-linked SWE-chat sessions.
- In 166 collected gh-aw runs, none of 763 recovered programs appeared in full in the threat detector's inputs or transcript.
- In the controlled run, the threat detector raised no alarm. The agent log showed the installation command but not the package code that sent the decoy secret.
- The external session record retained code that the runtime monitor missed without warning. Two models investigating local runs with the same package could use the requests to identify which jobs sent the secret and the downloaded source to identify the responsible line.
- In eight paired scripted trials, downloaded code allowed a model to distinguish programs that sent a secret from programs that sent a public file in every pair when the model did not see the requests.

## Relevance to Our Domain
This is directly relevant to CI/CD and coding-agent supply-chain security. Patch review alone is insufficient when execution can happen outside the diff. The paper motivates runtime code provenance, secret isolation, dependency inspection, and monitoring outside the agent's own log.

## References
- Paper: https://arxiv.org/abs/2612.41217
- HTML: https://arxiv.org/html/2612.41217
- PDF: https://arxiv.org/pdf/2612.41217
- Related architecture: https://github.github.com/gh-aw/introduction/architecture/
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2612.41217

## Grounding
Checked on 2026-12-26 against the arXiv abstract, HTML, and PDF full text, including the prevalence tables and controlled experiments. The prior Semantic Scholar citation lookup returned HTTP 403 for this paper.

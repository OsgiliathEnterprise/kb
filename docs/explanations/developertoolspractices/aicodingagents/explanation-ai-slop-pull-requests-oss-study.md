---
title: An Empirical Study of Maintainer-Identified AI Slop Pull Requests in FOSS Projects
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: 'arXiv: An Empirical Study of Maintainer-Identified AI Slop Pull Requests
  in FOSS Projects (arXiv:2611.15159)'
source_url: https://arxiv.org/abs/2611.15159
date: 2026-12-20
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# AI Slop Pull Requests: What Maintainer-Flagged PRs Reveal About GenAI's Burden on FOSS

## Overview

Raskin, Devroey & Vanderose (arXiv:2611.15159, cs.SE, 2026-11-11, 12 pp.) study **maintainer-identified AI slop PRs** — low-quality, low-value generated PRs explicitly flagged as "slop" by maintainers — at the **project level**. Past work framed AI slop theoretically, at platform level, or via practitioner accounts; this is the first project-level empirical study of PRs maintainers themselves marked as slop.

## Method

Mixed-methods: trace the origins of maintainer-identified AI slop PRs, quantify their volume in FOSS projects, describe their characteristics, and analyse maintainers' stated (or absent) reasons for flagging/closing them.

## Key Findings

- **Volume trend**: maintainer-identified AI slop PRs rose from mid-2025, **peaking in May 2026** (new slop PRs in 2026 grew sharply, e.g. 62 in January alone).
- **Shape**: slop PRs are **mostly additive** (new code/files rather than fixes), **rarely merged**, and **typically closed within 3 days**.
- **Disclosure**: authors disclosed AI use in only **14%** of cases (+1% more only after a maintainer asked).
- **Maintainer response opacity**: most PRs are closed or marked slop **without any reason given**; open-coded reasons span concrete elements (e.g. build failures) to ideological or intuitive judgements ("looks AI to me").
- **Conclusion**: an early-stage phenomenon putting real pressure on maintainers; the authors call for a shift in current open-source development practices.

## Relevance to Our Domain

This is our world: coding agents (including this one) submit changes to repos with human maintainers. Actionable lessons for AI-assisted development pipelines:

- Run full build + test + lint **before** proposing a PR; never submit on green intentions — build failures are among the few concrete slop signals maintainers cite.
- **Disclose AI use proactively** (the 14% norm means disclosure is scarce and undisclosed PRs feed the "looks AI to me" heuristic that burns all agent contributors).
- Expect fast closure without feedback: assume ~3-day, reason-free triage; small, focused, well-described diffs beat large speculative additive ones.
- The "additive, rarely merged" pattern suggests maintainers treat net-new generated code as the highest-suspicion class — fixes-with-tests are a better agent contribution posture.

## Ecosystem Context (added 2026-12-20, KB Zookeeper enrichment)

- LF Research survey: 59% of maintainers report growing OSS contributions, but estimate **~25% of incoming PRs are low-quality "AI slop"** — platform-level corroboration of the trend this study measures at project level.
- A companion 2026 study ("We Permit the Use of AI, but […]") catalogues **ten maintainer countermeasures** against AI slop, targeting pull requests, users, and autonomous agents — useful design constraints for any agent that contributes upstream.

## Verification / Correction

- Abstract, authors (Raskin, Devroey, Vanderose), and submission date verified via arXiv 2026-12-20.
- **Correction**: an earlier note draft carried the title "The Rise of AI Slop Pull Requests: A Large-Scale Study in Open-Source Python Projects" and statistics of "3,334 agent-generated PRs across 231 Python projects" evaluated on five quality axes — **not in the paper**. The actual study analyses *maintainer-flagged* slop PRs with the findings above (see arXiv:2611.15159 abstract).

## References

- Paper: https://arxiv.org/abs/2611.15159 (cs.SE, submitted 2026-11-11, DOI 10.48550/arXiv.2611.15159)
- Semantic Scholar: https://api.semanticscholar.org/graph/v1/paper/arXiv:2611.15159
- Related: LF Research GenAI-in-OSS survey (2026); "We Permit the Use of AI, but […]" maintainer-countermeasures study (2026)

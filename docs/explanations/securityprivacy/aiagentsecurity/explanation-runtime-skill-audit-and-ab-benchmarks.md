---
title: Runtime Skill Firewalls and Repository-Specific Agent A/B Tests
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: DEV.to Tech News
source_url: https://dev.to/kimsang766/i-audited-25-public-claude-skills-2400-ab-agent-trials-why-static-scanners-vibe-benchmarks-md3
date: '2026-12-29'
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Runtime Skill Firewalls and Repository-Specific Agent A/B Tests

The article audits community Claude skills and connects two engineering controls: `agentwall` for pre-execution policy checks and `prove-it` for repository-specific A/B benchmarks. Both are open-source, MIT-licensed projects maintained by the article author with commercial integration offered; their claims were not independently validated in this run.

## Runtime firewall model

`agentwall` describes a local interception layer for shell commands, file operations, web requests, and MCP calls. Its README advertises checks before execution, confirmation for high-impact actions, response secret scrubbing, and sub-millisecond or sub-55 ms enforcement depending on the section. Those latency claims should be measured rather than treated as guarantees.

Useful commands shown by the project:

```bash
npx agentwall-cli install
npx agentwall-cli scan
npx agentwall-cli demo
```

Before installing, inspect the package, source, hook changes, and MCP configuration. Running an unfamiliar security tool through `npx -y` expands its initial attack surface. A runtime firewall should complement—not replace—least-privilege agent settings, sandboxing, secret isolation, and review of committed settings.

## Measure instructions on your own repository

`prove-it` describes disposable git worktrees, held-out tests mined from real commit history, and paired baseline-versus-instruction runs with confidence intervals. Its documented quickstart is:

```bash
npx prove-it-cli init --from-git 5 --verify "npm test" --skill DietrichGebert/ponytail/skills/ponytail
npx prove-it-cli run --runs 5 --parallel 2
```

The DEV.to article uses `run --runs 3 --parallel 2`, while the README example uses 5 runs and 2 parallel workers. Treat both as examples and inspect the execution plan before spending API credits. The important design properties are isolation, held-out grading, repeated runs, token/cost accounting, and explicit outcomes such as `PROVEN`, `MIXED`, `INCONCLUSIVE`, `WORSE`, or `HURTS`. A generic leaderboard cannot establish that an instruction helps on another codebase.

**Evidence gap:** the article's 2,400 seeded Monte Carlo A/B experiments (600 trials across 4 designs) and reported improvements are author-reported results from its own tooling. They should not be quoted as independent benchmark evidence without reproduction and statistical review.

## References

- [DEV.to article](https://dev.to/kimsang766/i-audited-25-public-claude-skills-2400-ab-agent-trials-why-static-scanners-vibe-benchmarks-md3)
- [agentwall repository](https://github.com/kim40404/agentwall)
- [prove-it repository](https://github.com/kim40404/prove-it)
- [Related KB note: agent permission policy](explanation-coding-agent-autonomy-settings-policy.md)

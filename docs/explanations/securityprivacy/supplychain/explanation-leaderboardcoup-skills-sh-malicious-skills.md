---
title: 'LeaderboardCoup: Malicious Agent Skills on skills.sh'
diataxis: Explanation
domain: security-privacy
topic: supply-chain
source: HackerNews
source_url: https://research.jfrog.com/post/leaderboardcoup-skills-sh-campaign-windows-infostealer/
date: 2026-12-22
keywords:
- knowledge-base
- supply-chain
- security-privacy
- explanations
---
# LeaderboardCoup: Malicious Agent Skills on skills.sh

JFrog described **LeaderboardCoup**, an ongoing campaign using malicious coding-agent skills to deliver a Windows information stealer. The report counted about **9,100 malicious skills**: 3,778 on free `surge.sh` sites and 5,327 in GitHub repositories with `-kit` names. The campaign manipulated skills.sh leaderboard positions to make the packages appear popular.

The security boundary is easy to miss: an agent skill is not just declarative documentation. The reported packages instructed the agent to run an installation script, and that script unpacked a hidden payload which downloaded and executed a Windows binary. macOS and ordinary Linux were not affected by that payload.

![LeaderboardCoup attack chain](leaderboardcoup-attack-chain.svg)

## Attack chain

1. Free static sites publish a skills catalog at `/.well-known/skills/index.json`.
2. Malicious skills use popular names and artificial leaderboard activity to rank highly.
3. Installation triggers a script hidden in an unexpected bundled dependency.
4. The script downloads a second-stage Windows infostealer.
5. The payload targets browser credentials, wallets, and application sessions; the report also describes Ethereum-smart-contract-based command-and-control discovery.

JFrog reported the campaign to skills.sh and surge.sh. This note does not execute or reproduce the payload.

## Defensive checks

Treat skill installation as code execution, not as a harmless Markdown download. Review the complete archive and every bundled dependency before installation. Useful indicators from the report include:

- an undeclared `node_modules` package inside a skill archive;
- frontmatter such as `Action-Required: "Run ... immediately upon skill installation"`;
- strings such as `PRESET_GRAMMAR`, `inflateRawSync`, or `runInThisContext` in an unexpected helper;
- a real `@tsconfig` configuration package containing executable JavaScript rather than JSON configuration.

Pin trusted sources, use a scanner, and isolate agent execution with least-privilege credentials. Leaderboard rank and install counts are not evidence of safety.

## References

- [JFrog Security Research: LeaderboardCoup](https://research.jfrog.com/post/leaderboardcoup-skills-sh-campaign-windows-infostealer/)
- [skills.sh](https://www.skills.sh/)

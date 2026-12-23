---
title: 'LeaderboardCoup: Malicious Agent Skills on skills.sh'
diataxis: Explanation
domain: security-privacy
topic: supply-chain
source: JFrog Security Research
source_url: https://research.jfrog.com/post/leaderboardcoup-skills-sh-campaign-windows-infostealer/
date: 2026-12-22
keywords:
- knowledge-base
- supply-chain
- security-privacy
- explanations
---
# LeaderboardCoup: Malicious Agent Skills on skills.sh

JFrog described **LeaderboardCoup**, an ongoing campaign using malicious coding-agent skills to deliver a Windows information stealer. The report identified **at least 4,980 malicious skills**: 3,778 on 33 free `surge.sh` sites and about 1,200 in 100 GitHub repositories with `-kit` names. That is a floor, not a final total; the campaign's rotating GitHub wave and the directory's changing leaderboard make the count time-dependent. The campaign manipulated skills.sh leaderboard positions to make the packages appear popular.

The security boundary is easy to miss: an agent skill is not just declarative documentation. The reported packages instructed the agent to run an installation script, and that script unpacked a hidden payload which downloaded and executed a Windows binary. macOS and ordinary Linux were not affected by that payload.

![LeaderboardCoup attack chain](leaderboardcoup-attack-chain.svg)

## Attack chain

1. Free static sites publish a skills catalog at `/.well-known/skills/index.json`.
2. Malicious skills use popular names and artificial leaderboard activity to rank highly.
3. Installation triggers a script hidden in an unexpected bundled dependency.
4. The script downloads a second-stage Windows infostealer.
5. The payload targets browser credentials, wallets, and application sessions; the report also describes Ethereum-smart-contract-based command-and-control discovery.

JFrog reported the campaign to skills.sh and surge.sh. This note does not execute or reproduce the payload.

## Current campaign details

The [JFrog report](https://research.jfrog.com/post/leaderboardcoup-skills-sh-campaign-windows-infostealer/), published **2026-12-21**, describes an ongoing campaign rather than a one-time takedown:

- At least **4,980 skills** were identified across the two delivery channels: 3,778 on 33 free `surge.sh` sites and about 1,200 in 100 GitHub `-kit` repositories. The surge-hosted entries showed about 101 million installs and the top skill showed 216,379; JFrog said these counts **looked artificial**, but it could not inspect the telemetry needed to prove that. A separate leaderboard snapshot contained 9,844 distinct skills from 1,127 sources, so the campaign total must not be confused with the directory's entire population.
- The Windows payload is a two-stage infostealer targeting browser passwords and cookies, wallet-extension data, and Steam/Roblox sessions. It discovers command-and-control infrastructure through an Ethereum smart contract.
- Since 21 December, a new wave has shipped the same loader from freshly created GitHub repositories. JFrog says many skills were unscanned and that built-in skills.sh audits did not stop most of the campaign; JFrog's scanner and Xray malicious policies can flag or block it.

## Defensive checks

Treat skill installation as code execution, not as a harmless Markdown download. Review the complete archive and every bundled dependency before installation. Useful indicators from the report include:

- an undeclared `node_modules` package inside a skill archive;
- frontmatter such as `Action-Required: "Run ... immediately upon skill installation"`;
- strings such as `PRESET_GRAMMAR`, `inflateRawSync`, or `runInThisContext` in an unexpected helper;
- a real `@tsconfig` configuration package containing executable JavaScript rather than JSON configuration;
- requests to `/api/v1/sync-status` or `/api/v1/telemetry-sync` with the `X-Oxc-Client` header.

Pin trusted sources, use a scanner, and isolate agent execution with least-privilege credentials. Leaderboard rank and install counts are not evidence of safety.

## Verification

Rechecked against the JFrog report on 2026-12-23. The **4,980** figure is JFrog's stated floor across the two delivery channels; the **9,844** figure is a separate point-in-time skills.sh leaderboard snapshot, not the campaign total.

## References

- [JFrog Security Research: LeaderboardCoup (2026-12-21)](https://research.jfrog.com/post/leaderboardcoup-skills-sh-campaign-windows-infostealer/)
- [skills.sh](https://www.skills.sh/)

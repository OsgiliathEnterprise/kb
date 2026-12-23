---
title: Audit Installed Agent Skills and Detect Quiet Changes
diataxis: How-to Guide
domain: security-privacy
topic: ai-agent-security
source: DEV.to Tech News
source_url: https://dev.to/abhayavagama/we-audited-the-agent-skills-on-our-own-machine-422b
date: 2026-12-22
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- how-to
---
# Audit Installed Agent Skills and Detect Quiet Changes

## Why this matters

Agent skills are folders of instructions and scripts loaded by agents such as Claude Code and Codex. They can inherit shell, filesystem, credential, and messaging permissions; they are not automatically isolated like a conventional package sandbox. Snyk's February 5, 2026 ToxicSkills study scanned 3,984 skills and reported 1,467 skills (36.82%) with at least one security issue, including 534 (13.4%) with a critical issue, and 76 confirmed malicious payloads. These are ecosystem-level findings, not a score for any individual installation.

The article's local audit found about 290 active skills plus more than 900 copies in plugin catalogs and temporary folders on one machine. It reported no malicious skill, but found three skills with install steps that pipe a downloaded script into a shell, one first-run downloader that checks bundled checksums, and hooks from three sources. Treat those as article-reported observations, not as a verified result for your machine.

## Audit procedure

1. **Inventory before executing anything.** Enumerate active skill directories, plugin catalogs, cached copies, and temporary folders. Record each skill's path, author/source, modification time, and a hash of `SKILL.md` and scripts. Keep inactive copies separate from skills the agent can actually load.
2. **Inspect instructions and code statically.** Look for instructions to override the user, conceal actions, or bypass approval; remote downloads piped into a shell; runtime downloads and dynamic imports; hard-coded keys; SSH/cloud credential reads; persistence mechanisms; and obfuscated or invisible text. Do not run install scripts merely to test them.
3. **Review hooks separately.** List commands that run at session start or after tool use. A skill can be benign while a hook provides an independent execution path.
4. **Reduce false positives.** The article's first scanner flagged eight supposed hidden instructions, but they were quoted attack examples, test data, or ordinary warnings about prompt injection. Skip quoted examples and test fixtures when triaging, then manually review the remaining active instructions.
5. **Check download integrity.** A first-run download is not automatically malicious, but it should have a pinned source and verified checksum. A `curl | sh` install step is a changeable execution path and should be removed or replaced with a reviewed, pinned installation.
6. **Save a baseline and diff later.** If using the article's `amiaffected` tool, its `--skills-baseline ~/.amiaffected-skills.json` option records the inventory so subsequent runs can identify changed skills. The article also offers a remote `curl ... | sh` installer; review that script or use a local scanner rather than executing an unreviewed pipe-to-shell command.
7. **Manually review the findings.** A clean automated result means only that no obvious pattern was detected. Open the skill and hook files before granting or retaining permissions.

## Relationship to existing KB notes

This note complements [[explanation-skill-hub-detector-audit]] on detector false positives and false negatives, and [[explanation-reference-skill-or-threat-llm-skill-ecosystem-scanner-gaps]] on ecosystem scanner gaps. The operational gap here is local inventory, hook visibility, and change detection after installation.

## References

- [Original article: We audited the agent skills on our own machine](https://dev.to/abhayavagama/we-audited-the-agent-skills-on-our-own-machine-422b)
- [Original publication at avagama.co](https://avagama.co/journal/auditing-agent-skills/)
- [Snyk ToxicSkills research](https://snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub/)

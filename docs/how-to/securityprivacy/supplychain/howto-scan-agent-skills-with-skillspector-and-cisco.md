---
title: Scan agent skills with SkillSpector and Cisco skill-scanner
diataxis: How-to Guide
domain: security-privacy
topic: supply-chain
source: DZone
source_url: https://dzone.com/articles/ai-agent-skill-security
date: '2026-12-24'
keywords:
- knowledge-base
- supply-chain
- security-privacy
- how-to
---
# Scan agent skills with SkillSpector and Cisco skill-scanner

A hands-on DZone comparison ran NVIDIA SkillSpector 2.12.0 and Cisco AI Defense skill-scanner 2.3.2 against 22 skills. The combined 60 findings reduced to one clearly actionable issue: two skills used `npx` with an unpinned package. Pin the package version.

## Install and run both scanners locally

```shell
uv tool install git+https://github.com/NVIDIA/skillspector.git
uv tool install cisco-ai-skill-scanner

skillspector scan ./skills/ --recursive --no-llm --format json --output skillspector.json
skill-scanner scan-all ./skills/ --recursive --use-behavioral --lenient --format json --output cisco.json
```

The example uses static analysis only: no LLM, API key, or skill content leaving the machine. `--lenient` allows Cisco to accept folders that do not exactly follow the Agent Skills specification.

## Read findings instead of trusting a score

In the reported run, SkillSpector produced 27 findings in 8 skills, including 6 critical, 8 high, and 13 medium. Many were keyword false positives: the word `arsenic` in a protein-powder advertisement, `Always respond` in an email framework, and `Access token` in CMS preview notes. Cisco produced 33 findings, 25 of them informational about missing license declarations. Its two high findings concerned packaged `.skill` files it could not open, while SkillSpector could unpack them.

Use both outputs as leads, then inspect the actual files and runtime behavior.

## Pre-install checklist

1. Read every file, including compiled, zipped, and Office-document contents.
2. Find `curl`, `wget`, `npx`, `pip install`, and `git clone`; pin every downloaded package.
3. Run both scanners and review the findings rather than the headline verdict.
4. Check the marketplace verdict when installing from skills.sh or ClawHub.
5. Make the first run in a throwaway container or fresh user account with no tokens loaded.

The article also cites Trail of Bits' malicious-skill tests: static scanners can miss payloads hidden behind blank lines, `.pyc` files, `.docx` archives, or malicious registry configuration. A clean scanner result is therefore not proof of safety.

## References

- [DZone: Two Open-Source Scanners on 22 Agent Skills](https://dzone.com/articles/ai-agent-skill-security)
- [Original DEV.to article linked by DZone](https://dev.to/vestival/i-ran-two-skill-scanners-on-my-own-agent-skills-one-said-do-not-install-59hk)

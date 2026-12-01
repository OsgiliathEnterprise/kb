---
title: Out-of-Band Reviewer Gates for Agent-Executed Privileged Scripts
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: DEV.to Tech News
source_url: https://dev.to/airbone42/my-ai-reviewer-rejected-two-of-my-agents-root-scripts-in-two-days-both-times-it-was-right-1j0m
date: 2026-12-01
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Out-of-Band Reviewer Gates for Agent-Executed Privileged Scripts

## Overview

When coding agents hold credentials that can modify real infrastructure, the failure mode is not (only) malicious behavior — it's **drift between stated intent and actual code**. An agent writing "security updates" may also run a full upgrade, purge unmentioned packages, and reboot the VM even when the update step failed. Nothing malicious; the agent simply wrote the reason from its *intent* and the script from its *habits*. A human skimming "security updates" would have approved it.

The pattern that catches this: agents **don't hold root**. When one needs to change something on a host, it writes a script and a reason; both go to a **reviewer model outside the agent**, which decides pass / ask-a-human / reject.

## The Pattern

```
Agent (no credentials) ──writes──> script + stated reason
                                      │
                                      ▼
                     Out-of-band Reviewer model (narrow job:
                     "does the code match the reason, and is
                     the reason enough?")
                          │            │            │
                        pass        ask me       reject (+why)
```

Rules the reviewer enforces:

- **Anything that deletes, and anything that adds access or data, must be named in the stated reason.** An unstated backup-file cleanup is a rejection until it's declared.
- The reason should be **generated from the commands themselves** (what gets upgraded, which images are pulled, which VM restarts), not from the agent's intent — this closes the intent/habit gap.
- Side effects must be **conditional on success**: a reboot only runs after a successful update, never as an unconditional final line.

## Why It Worked: Two Real Rejections

**Rejection 1 — "Security updates".** The script did the stated job plus more (full upgrade, purged packages, unconditional reboot). Underneath was a nastier bug: the `guest-exec` call returns **exit code 0 even when the command inside fails** — the real exit code is only in the JSON payload. So "reboot after update" was actually "reboot regardless". A reviewer comparing code against reason caught what a human skim would not.

**Rejection 2 — the cleanup nobody mentioned.** A script for an unrelated change also deleted old backup files. Sensible, but undeclared. The agent resubmitted with the cleanup named and it passed. This is the pattern working as designed: declaration, not prohibition.

## Why the Guard Can't Live Inside the Agent

The reviewer is only useful because it is **outside** the agent's trust boundary. Rules written into the agent's own config can be edited by the agent (directly or via prompt injection). An in-agent self-check is a rule the system being checked can rewrite; an out-of-band reviewer with a narrow, fixed job is not. This is the same principle as least privilege and separation of duties: the auditor must not control the audited surface.

Related hardening ideas from the article's planned playbook: risk tiers per operation, approvals **bound to a plan hash** (an approval covers exactly this script, not "whatever you do next"), bundling approvals per task, and templates for reviewer prompts. An open-source permission linter for checking agent setups is available as a starting point.

## Key Takeaways

1. The unit of review is the **script + reason pair**, not either alone — the security property is their agreement.
2. Generating the stated reason *from the commands* (not from intent) removes the largest source of drift.
3. A second model with a narrow job ("does the code match the reason?") catches exactly the class of errors humans click through, at machine speed.
4. The guard must sit outside the agent's writable surface — in-agent rules are editable by the agent.

![Out-of-band reviewer gate diagram](explanation-out-of-band-reviewer-gate-agent-root-scripts.svg)

## References

- [My AI reviewer rejected two of my agent's root scripts in two days. Both times it was right (DEV.to, source article)](https://dev.to/airbone42/my-ai-reviewer-rejected-two-of-my-agents-root-scripts-in-two-days-both-times-it-was-right-1j0m)
- [agent-permission-linter (open-source tool referenced in the article)](https://github.com/airbone42/agent-permission-linter)

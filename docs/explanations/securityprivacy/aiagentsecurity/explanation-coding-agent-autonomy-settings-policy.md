---
title: Coding Agent Autonomy Is an Access Policy
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: DZone AI/ML
source_url: https://feeds.dzone.com/link/23558/17578454/ai-coding-agent-permissions
date: '2026-12-29'
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Coding Agent Autonomy Is an Access Policy

A coding agent's autonomy is determined largely by settings files, not by the model alone. Those files answer the same question as an IAM policy: which actions may run without a human in the loop? They should therefore receive access-policy review, including diff review.

## Effective policy sources

For Claude Code, the article distinguishes:

- committed project settings such as `.claude/settings.json`, which can enter pull-request review;
- local `.claude/settings.local.json`, where “yes, and don't ask again” approvals accumulate;
- organization-managed settings, which also affect the effective policy.

Running `/permissions` lists rules and the settings file that supplied them. A local file being gitignored reduces accidental commits but is not a security boundary: it remains effective on the machine and does not appear in the repository diff. Settings-file location and managed/local precedence can vary by Claude Code version and OS; use the official settings documentation for the installed version.

Anthropic's auto-mode research reports that users accept 93% of manual approval prompts in practice. That vendor-reported figure illustrates approval fatigue; it is not a universal measurement for every agent product.

## Review procedure

1. Run `/permissions` and inspect every allow rule, including local and managed sources.
2. Review committed settings changes as you would a firewall-rule diff. Separately inspect local files because they will not appear in that diff.
3. Keep allowlists short and explicit. Let anything not listed ask for approval; deny credentials, SSH keys, system folders, access-control changes, and deployments by default.
4. Test the effective policy with harmless fixtures. For example, place a dummy configuration file in a sibling directory, add a deny rule covering it, and verify that the read is refused while a repository fixture still reads without a prompt.
5. Apply a reversibility test to each action. Local reads, tests, and branch edits are usually reversible; `curl`, package installation, branch resets, and pushes to shared state usually require approval every time.
6. Review the agent's plan and final diff even when every prompt was approved. Approval clicks do not replace code review.

This complements the existing KB note on secrets leaked through “don't ask again” rules. Saved command rules can embed credentials; third-party analysis describes this risk, but it is not a claim from the DZone article itself. Treat such rules as sensitive and use hard read-denial rules, secret scanners, and credentials supplied through a secrets manager rather than inline command text.

## References

- [DZone article: Securing AI Coding Agent Access](https://dzone.com/articles/ai-coding-agent-permissions)
- [RSS feed link](https://feeds.dzone.com/link/23558/17578454/ai-coding-agent-permissions)
- [Anthropic: Claude Code auto mode research](https://www.anthropic.com/research/claude-code-auto-mode)
- [Levels of Autonomy for AI Agents](https://arxiv.org/abs/2506.12469)
- [Claude Code settings documentation](https://code.claude.com/docs/en/settings)
- [Claude Code permissions documentation](https://code.claude.com/docs/en/permissions)
- [Apiiro analysis of secrets in agent settings](https://apiiro.com/blog/coding-agents-leaking-secrets-github-dont-ask-again) — third-party source
- [Related KB note: secrets in agent settings](explanation-claude-code-dont-ask-again-secret-leaks.md)

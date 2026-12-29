---
title: Restrict Claude Gmail Sending, Replying, and Forwarding Tools
diataxis: How-to Guide
domain: security-privacy
topic: email-security
source: DEV.to Tech News
source_url: https://dev.to/bbt-id/claude-kini-bisa-mengirim-gmail-anda-jadi-di-osfoundry-suggest-reply-lah-tempat-draf-tetap-menjadi-1f64
date: '2026-12-29'
keywords:
- knowledge-base
- email-security
- security-privacy
- how-to
---
# Restrict Claude Gmail Sending, Replying, and Forwarding Tools

The Gmail API does not provide a scope that allows draft creation but prohibits sending. `gmail.compose` covers both composing and sending. Therefore, the reliable boundary is the connector's tool-permission layer, not the OAuth scope alone.

![Claude Gmail tool permission boundary](claude-gmail-tool-permissions.svg)

## Procedure

1. **Block outward-facing tools.** In the Claude Google connector permissions, set send, reply, and forward to **Blocked**. Keep draft creation at **Needs approval** if drafts should not be created automatically.
2. **Use Manual approval mode.** Do not grant blanket approval to scheduled runs. Auto mode and `Always allow` can remove the human confirmation that the tool boundary is meant to preserve.
3. **Audit scheduled tasks.** Review recurring inbox tasks for permanent approval. A scheduled task can read unread mail and act without a person reviewing each run.
4. **For Claude Code, inspect actual MCP tool names.** Run `/mcp`, then add deny rules for the send, reply, and forward tools. Tool names have the form `mcp__claude_ai_<server>__<tool>`. Deny rules are evaluated before ask and allow rules; an allow rule cannot reopen a denied tool.
5. **Test the complete path.** Exercise interactive and scheduled runs with Auto and Manual modes, and verify that outward actions are blocked even when a prompt attempts to override the configuration.

## Security interpretation

A draft-only design reduces outward damage but does not make email input safe: injected instructions can still create junk drafts or cause other permitted actions. Keep tool permissions narrow, require approval for state-changing actions, and treat email content as untrusted input.

The source's osFoundry “Suggest reply” design is a separate architectural example: the model receives text and returns JSON for a human-editable draft, while only human-controlled Send and Send later actions can transmit email. That design should not be confused with workspace agents that are explicitly granted server-side sending authority.

## References

- [Original article (Indonesian): Claude Gmail capabilities and tool restrictions](https://dev.to/bbt-id/claude-kini-bisa-mengirim-gmail-anda-jadi-di-osfoundry-suggest-reply-lah-tempat-draf-tetap-menjadi-1f64)
- [Claude Google Gmail connector documentation](https://claude.com/docs/connectors/google/gmail)
- [Google Gmail API OAuth scopes](https://developers.google.com/workspace/gmail/api/auth/scopes)
- [Claude Code permissions documentation](https://code.claude.com/docs/en/permissions)

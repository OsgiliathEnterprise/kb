---
title: 'OpenGTM: local-first outbound architecture, SQLite state, and reply suppression'
diataxis: Explanation
domain: developer-tools-practices
topic: workflow-automation
source: DEV.to Tech News
source_url: https://dev.to/carl_grant/i-hit-a-30-card-wall-testing-an-ai-outbound-tool-so-i-built-an-open-source-one-with-python-and-3mho
date: '2026-12-27'
keywords:
- knowledge-base
- workflow-automation
- developer-tools-practices
- explanations
---
# OpenGTM: local-first outbound architecture, SQLite state, and reply suppression

OpenGTM is a local-first Python application for B2B outreach. The source article and repository describe a small application served on port 4317, with SQLite for leads, sends, suppressions, replies, and an outbox. Groq is used for analysis and reply classification, Serper for discovery, and plain SMTP/IMAP for mailbox integration. These are source claims, not independently validated performance results.

## Architecture

1. **Discovery and verification:** the application looks for published same-domain email addresses and checks DNS MX records and SMTP before treating a lead as verified. It does not guess `info@` or `sales@` addresses.
2. **Persistent state:** SQLite stores leads, sends, suppressions, replies, and queued outbox entries. This is the duplicate-prevention boundary.
3. **Sending controls:** volume is split across up to two SMTP mailboxes. The repository documents `OPENGTM_DAILY_CAP`, defaulting to 30 per account, with excess leads queued rather than sent immediately.
4. **Reply watcher:** an IMAP poller checks `FROM` and `MESSAGE-ID` headers every five minutes and downloads full bodies only for relevant leads.
5. **Classification and suppression:** replies are classified as hot, warm, question, out-of-office, not interested, or unsubscribe. Natural opt-outs and hard bounces are suppressed automatically.
6. **Grounded replies:** saved booking, pricing, and demo resources are used to draft threaded replies. Missing resources are flagged instead of invented.

The repository quick start is:

```bash
git clone https://github.com/CarlGrantAcquah/OpenGTM
cd OpenGTM
cp .env.example .env
python3 -u app.py
```

It then serves `http://localhost:4317`. API keys and mailbox credentials belong in `.env`, not in source code.

## Safety and evidence boundaries

- The article is promotional and includes cold-email deliverability claims; those claims should not be treated as benchmark evidence.
- Cold outreach must comply with applicable law, mailbox-provider rules, and recipient consent expectations. Suppression and caps are useful controls, not a substitute for compliance.
- The repository README also contains a local-credit modification command; it is not needed to understand the architecture and is intentionally omitted here.

![OpenGTM local-first outbound flow](opengtm-local-flow.svg)

## References

- [Original DEV.to article — I hit a $30 card wall testing an AI outbound tool](https://dev.to/carl_grant/i-hit-a-30-card-wall-testing-an-ai-outbound-tool-so-i-built-an-open-source-one-with-python-and-3mho)
- [OpenGTM repository and architecture documentation](https://github.com/CarlGrantAcquah/OpenGTM)

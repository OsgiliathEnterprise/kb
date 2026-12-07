---
title: Auditing an SPF 10-Lookup Budget Before Your Sending Domain PermErrors
diataxis: How-to Guide
domain: security-privacy
topic: email-security
source: DEV.to Tech News
source_url: https://dev.to/hugo_he_0c888c1cee716bc47/why-b2b-outreach-domains-break-at-10-spf-lookups-and-5-hard-bounces-an-engineering-field-guide-b8c
date: 2026-12-07
keywords:
- knowledge-base
- email-security
- security-privacy
- how-to
---
# Auditing an SPF 10-Lookup Budget Before Your Sending Domain PermErrors

Symptom this diagnoses: the *same* domain passes SPF for one sending service and returns `PermError` for another, and spot checks never catch it. The root cause is usually RFC 7208's DNS-lookup cap being hit by stacked `include:` terms, combined with left-to-right evaluation hiding the failure. Treat deliverability as a DNS/SMTP state machine and you can reproduce the failure before spam complaints climb.

## Step 1 — Know the counting rules (RFC 7208 §4.6.4)

- An SPF evaluator allows **up to 10 DNS-triggering terms**; reaching an **11th forces `PermError`** (§2.6.7).
- **Count toward the cap:** `include`, `a`, `mx`, `ptr`, `exists`, `redirect` — **including every nested lookup inside each `include:` target** (one shared counter).
- **Cost 0:** `ip4`, `ip6`, `all`. The initial TXT query for your own SPF record also doesn't count.
- **Void-lookup limit:** a separate recommended cap of **2 void lookups** (targets returning `NXDOMAIN` or zero answers) — exceeding it also yields `PermError`.
- `PermError` means SPF cannot satisfy DMARC. An *aligned DKIM pass* can still satisfy DMARC — but any sending path without aligned DKIM then fails authentication outright.

## Step 2 — Trace the recursive include tree

```bash
dig +short TXT example.com
# then recurse into every include: target
dig +short TXT spf.mail.qq.com
dig +short TXT sendgrid.net
dig +short TXT _spf.google.com
```

Worked example — `v=spf1 include:spf.mail.qq.com include:sendgrid.net include:_spf.google.com ~all`:

| include | terms | why |
|---|---|---|
| `spf.mail.qq.com` (Tencent Exmail) | **8** | 1 top-level + 7 nested includes (`qq-a/b/c`, `biz-a/b/c/d`; children publish `ip4` only) |
| `sendgrid.net` | **up to 2** | 1 top-level + nested `include:ab.sendgrid.net` |
| `_spf.google.com` | **1** | direct `ip4`/`ip6`, no nested includes (Microsoft 365's `include:spf.protection.outlook.com` also costs 1) |

**Worst case: 8 + 2 + 1 = 11 → `PermError`.** And because evaluation is **left to right, stopping on first IP match**, mail from Tencent passes within the first 8 terms, SendGrid can still match at term 9–10, and only the *third* provider's pool (Google, at term 11) fails. This is exactly why one inbox test passes while another fails, and why teams miss it until production headers from one sending pool start failing.

## Step 3 — Apply the four guardrails

1. **Isolate sending streams by subdomain.** Give CRM, transactional, and outreach traffic dedicated subdomains (separate `RFC5321.MailFrom`/`Return-Path` domains) so **each stream gets its own 10-term budget**.
2. **Prune unused includes; fix void lookups.** Decommissioned SaaS includes often still resolve (or return `NXDOMAIN`, burning the void budget).
3. **Treat SPF flattening cautiously.** Replacing `include:` with hardcoded `ip4` ranges cuts lookups, but cloud providers rotate IPs without notice — automate DNS sync if you flatten, or prefer subdomain isolation.
4. **Trace the full tree before launching a campaign**, per Step 2 (or with a recursive SPF calculator).

## Step 4 — Close the authentication chain (SPF alone is not enough)

SPF validates only the **envelope sender** (`RFC5321.MailFrom`), which breaks under forwarding. The complete stack:

- **DKIM (RFC 6376):** signs headers+body; verifier fetches the public key at `<selector>._domainkey.<domain>`. Use **2048-bit RSA** (RFC 8301 §3.2).
- **DMARC (RFC 7489, updated by RFC 9989/9990):** requires SPF *or* DKIM to pass **and align with the visible `From:` domain** (`RFC5322.From`), with XML aggregate reporting via `rua=`.
- Enforcer baselines: **Google** requires SPF-or-DKIM for all senders, and SPF+DKIM+DMARC plus user-reported spam rate **&lt; 0.3%** (keep &lt; 0.1%) for senders doing 5,000+/day. **Microsoft** (since 2025-05-05) requires passing, aligned SPF+DKIM+DMARC for 5,000+/day senders to Outlook/Hotmail/Live, rejecting non-compliant mail with **`550 5.7.515`**.

See the sibling note [Fixing Outlook.com's Silent DMARC Enforcement](howto-outlook-dmarc-enforcement-fix.md) for the no-DMARC-record `550 5.7.1 ... (AS9031519)` failure mode and the `p=none → p=quarantine → p=reject` escalation.

## Verification checklist

- [ ] `dig +short TXT` recursively over your envelope-sender domain: ≤ 10 DNS-triggering terms including nested includes.
- [ ] 0 targets returning `NXDOMAIN`/empty (void-lookup budget is 2).
- [ ] Every high-volume sending stream on its own subdomain with its own SPF/DMARC.
- [ ] Aligned DKIM (2048-bit) on every path that might hit a `PermError` day.
- [ ] `rua=` reporting address configured so alignment drift shows up in aggregate reports, not bounce logs.

## References

- DEV.to field guide: [Why B2B Outreach Domains Break at 10 SPF Lookups and 5% Hard Bounces](https://dev.to/hugo_he_0c888c1cee716bc47/why-b2b-outreach-domains-break-at-10-spf-lookups-and-5-hard-bounces-an-engineering-field-guide-b8c)
- RFC 7208 (SPF): [https://datatracker.ietf.org/doc/html/rfc7208](https://datatracker.ietf.org/doc/html/rfc7208)
- RFC 6376 (DKIM): [https://datatracker.ietf.org/doc/html/rfc6376](https://datatracker.ietf.org/doc/html/rfc6376)
- RFC 7489 (DMARC): [https://datatracker.ietf.org/doc/html/rfc7489](https://datatracker.ietf.org/doc/html/rfc7489)
- Google email sender guidelines: [https://support.google.com/a/answer/81126](https://support.google.com/a/answer/81126)
- Microsoft high-volume sender requirements: [Outlook's New Requirements for High-Volume Senders](https://techcommunity.microsoft.com/blog/microsoftthreatprotectionblog/strengthening-email-ecosystem-outlook%E2%80%99s-new-requirements-for-high%E2%80%90volume-senders/4399730)

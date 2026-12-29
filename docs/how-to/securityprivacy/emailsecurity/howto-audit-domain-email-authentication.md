---
title: Audit Domain Email Authentication with DNS
diataxis: How-to Guide
domain: security-privacy
topic: email-security
source: DEV.to Tech News
source_url: https://dev.to/gino_rangitaawa/we-audited-81-melbourne-smb-domains-via-live-dns-914-have-zero-dmarc-enforcement-2715
date: '2026-12-29'
keywords:
- knowledge-base
- email-security
- security-privacy
- how-to
---
# Audit Domain Email Authentication with DNS

Audit public `MX`, `TXT`, `CNAME`, and `_mta-sts` records for a domain before relying on SPF, DKIM, or DMARC. The article reports a live-DNS audit of 81 anonymised Melbourne small-business domains; it found configuration patterns, not breached servers or exotic exploits.

## Quick DNS checks

Replace `example.com.au` with the domain being audited:

```bash
# MX and SPF TXT
dig +short MX example.com.au
dig +short TXT example.com.au | grep -i "v=spf1"

# DMARC
dig +short TXT _dmarc.example.com.au

# Default Microsoft 365 DKIM CNAMEs
dig +short CNAME selector1._domainkey.example.com.au
dig +short CNAME selector2._domainkey.example.com.au

# Default Google Workspace DKIM TXT
dig +short TXT google._domainkey.example.com.au
```

What to look for:

- Exactly one `v=spf1` record, strictly under 10 DNS lookups. Watch nested `include:` chains, `a`, `mx`, and `redirect=`; the article describes `permerror` when evaluation exceeds the RFC 7208 lookup ceiling.
- For Microsoft 365, both `selector1` and `selector2` DKIM CNAMEs; for Google Workspace, the `google._domainkey` TXT record. A published record is not enough: signing must actually be toggled **On** in the admin portal.
- A DMARC record progressing safely from `p=none` while real `rua=` reports are watched, through `p=quarantine; pct=25`, `pct=100`, and finally `p=reject`.

## Why the article's sample matters

The reported results were:

| Check | Result |
|---|---:|
| Zero DMARC enforcement (missing or `p=none`) | 74 / 81 (91.4%) |
| DMARC completely missing | 37 / 81 (45.7%) |
| DMARC `p=none` | 37 / 81 (45.7%) |
| DMARC `p=quarantine` | 6 / 81 (7.4%) |
| DMARC `p=reject` | 1 / 81 (1.2%) |
| Default DKIM missing across Microsoft 365 and Google Workspace | 51 / 73 (69.9%) |
| SPF record missing entirely | 11 / 81 (13.6%) |
| SPF over the 10-lookup limit (`permerror`) | 2 / 81 (2.5%) |
| SPF at exactly 10 lookups | 2 / 81 (2.5%) |
| Duplicate `v=spf1` records (`permerror`) | 1 / 81 (1.2%) |
| MTA-STS policy missing | 81 / 81 (100%) |

`p=none` asks receivers to report spoofing but deliver anyway; it is not enforcement. Two domains exceeded the SPF lookup ceiling with 11 and 14 lookups, another had duplicate SPF records, and one used deprecated `ptr`. Some `rua=` report addresses pointed to unrelated companies or third-party hosts without external authorization; check the `_report._dmarc` authorization when using a report address.

Missing default DKIM can break DMARC alignment for forwarded email or legitimate third-party senders that do not have strict SPF alignment. That operational risk is one reason teams may leave DMARC at `p=none`, but it does not make `p=none` enforcement.

These DNS checks are a configuration audit, not proof that mail will be delivered or that a domain is secure against every lookalike-invoice attack. The sample is anonymised and should not be treated as a measurement of every Melbourne business.

## References

- [DEV.to: We audited 81 Melbourne SMB domains via live DNS](https://dev.to/gino_rangitaawa/we-audited-81-melbourne-smb-domains-via-live-dns-914-have-zero-dmarc-enforcement-2715)
- [Live domain checker mentioned by the article](https://www.kaitiaki-it.com/#check)
- [M365 and Google Workspace email security checklist](https://ginorangita.gumroad.com/l/m365-email-security-checklist)

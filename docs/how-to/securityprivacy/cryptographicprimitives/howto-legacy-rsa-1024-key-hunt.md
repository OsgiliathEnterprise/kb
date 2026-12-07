---
title: Finding and Replacing Legacy RSA-1024 Keys After the 2026 GPU Factoring Records
diataxis: How-to Guide
domain: security-privacy
topic: cryptographic-primitives
source: DEV.to Tech News
source_url: https://dev.to/tmgsvn/rsa-1024-risks-where-enterprises-should-find-and-replace-legacy-keys-2dbk
date: 2026-12-07
keywords:
- knowledge-base
- cryptographic-primitives
- security-privacy
- how-to
---
# Finding and Replacing Legacy RSA-1024 Keys After the 2026 GPU Factoring Records

**Why now:** RSA-260 and RSA-896 were factored in September 2026 using **GNFS with AI-assisted adaptation of the computation for GPUs**; the RSA-896 record took **~10 days on spare capacity of a GPU cluster**. The record's author assessed **RSA-1024 as vulnerable to organizations with data-center-scale GPU clusters** (Cognition estimated ~**30 million USD** at market GPU rental prices). These are feasibility/cost assessments about RSA-896-and-below — **the claims that RSA-2048 was broken are unfounded, and the records give no reason to replace RSA-2048 keys.** *(Note: independent corroboration of the factoring records was not found via web search during research; treat the records as reported by the source, a TMGS analysis republished on DEV.to.)*

RSA-1024 is the last size where "state-adjacent adversary with a GPU cluster" is a plausible budget line. Everything below 2048 bits should be treated as end-of-life inventory.

## Step 1 — Inventory: where RSA-1024 hides

The dangerous property is that old keys persist in places nobody audits, because they were deployed once and work fine:

| Location | Impact if the private key is factored |
|---|---|
| **DKIM signing keys** | Forged email that carries a **valid enterprise signature** — the most concrete blast radius |
| **SSH host keys** | Silent MITM of every client that auto-accepted the fingerprint (clients complain only when it *changes*) |
| **Internal CA certificates** | Interception of VPN, enterprise Wi-Fi, printers, cameras, IoT — devices that never got a cert rotation policy |
| **Code/document signing** | Trustworthy-looking malicious updates |
| **Legacy hardware/appliances** | Embedded keys that cannot be rotated at all — inventory these for retirement planning |

## Step 2 — Build the inventory mechanically

1. **Internal TLS scans** of every listening port (find server certs by key size, not by asking owners).
2. **Certificate exports from internal CAs** — enumerate issued-and-not-yet-expired certs, filter `keySize < 2048`.
3. **Recurring policy check**: a scheduled scan that *fails* (not just reports) if any RSA key below 2048 bits is found — the check must be recurring, since an inventory snapshot rots the day it's taken.
4. Add **SSH host keys explicitly** — they are the ones nobody remembers.

## Step 3 — Replace with a post-quantum-shaped migration path

- Minimum **RSA-2048**; **RSA-3072** for data needing long-term protection.
- Preferred where supported: **Ed25519 for SSH**, **ECDSA P-256 for certificates**.
- Make **algorithms and key lengths configurable, not hardcoded** — this is the cheap option that lets you later migrate to post-quantum algorithms without another architecture change. (Related: [PQC migration deadlines](../../../explanations/securityprivacy/tlsssl/explanation-post-quantum-migration-deadlines-december-2026.md).)

## Step 4 — Rotate DKIM without breaking outbound mail (dual-selector pattern)

The failure mode teams actually hit: deleting the old selector before the new one propagates, which hard-fails authentication for receivers that cached the old record. The safe sequence:

1. **Publish the new selector alongside the old one** (both DNS TXT records live).
2. **Switch outgoing mail signing** to the new key/selector.
3. Only after propagation + receiver cache expiry, **remove the old record**.

For keys in the CVE-2008-0166 32k-dictionary class, skip the grace period entirely (see [Twenty Years of CVE-2008-0166](../../../explanations/securityprivacy/emailsecurity/explanation-cve-2008-0166-dkim-20-years.md)); for RSA-1024 the dual-selector window is safe because factoring is data-center-budget expensive, not instantaneous.

## Verification checklist

- [ ] TLS scan + CA export produce a key-size census; zero RSA keys &lt; 2048 bits remain.
- [ ] SSH host keys enumerated (`ssh-keyscan` your own estate or read `/etc/ssh/`); all Ed25519 or ≥ RSA-3072.
- [ ] Recurring sub-2048-bit scan exists and alerts.
- [ ] DKIM rotation runbook is the dual-selector sequence above, not delete-then-add.
- [ ] Crypto parameters configurable per deployment to accept PQC algorithms later.

## References

- TMGS analysis (via DEV.to): [RSA-1024 risks: where enterprises should find and replace legacy keys](https://dev.to/tmgsvn/rsa-1024-risks-where-enterprises-should-find-and-replace-legacy-keys-2dbk)
- TMGS original: [RSA-1024 het an toan — doanh nghiep can ra soat](https://tmgs.vn/tin-tuc/rsa-1024-het-an-toan-doanh-nghiep-can-ra-soat-gi-i.96e38b35-6097-4bc8-bcee-424e998c27b4)
- Related vault notes: [Post-quantum migration deadlines (Dec 2026)](../../../explanations/securityprivacy/tlsssl/explanation-post-quantum-migration-deadlines-december-2026.md), [PQC migration timelines](../../../explanations/securityprivacy/quantumcryptography/explanation-pqc-migration-timelines-december-2026-actions.md), [CVE-2008-0166 DKIM keys](../../../explanations/securityprivacy/emailsecurity/explanation-cve-2008-0166-dkim-20-years.md)

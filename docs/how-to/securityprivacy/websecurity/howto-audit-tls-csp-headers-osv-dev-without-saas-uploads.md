---
title: How to Audit TLS/CSP Security Headers and Dependency CVEs Without Uploading
  Anything to SaaS
diataxis: How-to Guide
domain: security-privacy
topic: web-security
source: DEV.to Tech News
source_url: https://dev.to/karanyadav97/auditing-tlscsp-security-headers-osvdev-dependency-cves-and-nda-red-flags-without-saas-uploads-1hml
date: 2026-12-01
keywords:
- knowledge-base
- web-security
- security-privacy
- how-to
---
# How to Audit TLS/CSP Security Headers and Dependency CVEs Without Uploading Anything to SaaS

## Goal
Audit a production web app's security posture — TLS chain, CSP/HSTS header strength, SPF/DMARC records, and dependency CVEs — without uploading lockfiles or source to third-party scanners. The core idea: legacy header scanners often award a blanket "A" grade for *header presence* even when `Content-Security-Policy` allows `'unsafe-inline'` or `https:` wildcards, or `Referrer-Policy` leaks full query paths via `unsafe-url`. Real grading must parse directive strength.

> Note on the source: this article doubles as promotion of the author's all-in-one tool at `nandai.org/security-engine`. The techniques below (strict header grading, direct OSV API queries) are independently useful and can be built locally; verify any third-party "zero-upload" claim before trusting it with confidential data.

## Step 1 — Strict Header Grading Beyond Presence
Checking that `strict-transport-security` exists is table stakes; hardening requires parsing directive strength. Minimal TypeScript implementation:

```typescript
export interface HeaderAuditIssue {
  header: string;
  severity: 'high' | 'medium' | 'info';
  reason: string;
}

export function auditSecurityHeaders(headers: Record<string, string>): HeaderAuditIssue[] {
  const issues: HeaderAuditIssue[] = [];
  const hsts = headers['strict-transport-security'] || '';
  const maxAgeMatch = /max-age=(\d+)/i.exec(hsts);
  if (!maxAgeMatch || Number(maxAgeMatch[1]) < 31536000) {
    issues.push({
      header: 'strict-transport-security',
      severity: 'high',
      reason: 'Missing HSTS or max-age < 31536000s (1 year).',
    });
  }

  const csp = headers['content-security-policy'] || '';
  if (!csp) {
    issues.push({ header: 'content-security-policy', severity: 'high', reason: 'CSP header absent.' });
  } else {
    if (csp.includes("'unsafe-inline'") || csp.includes("'unsafe-eval'")) {
      issues.push({
        header: 'content-security-policy',
        severity: 'medium',
        reason: "CSP weakens XSS protection with 'unsafe-inline' or 'unsafe-eval'.",
      });
    }
    if (!/\bobject-src\s+'none'/i.test(csp)) {
      issues.push({ header: 'content-security-policy', severity: 'medium', reason: "Missing object-src 'none'." });
    }
  }
  return issues;
}
```

Grading rules demonstrated here: HSTS `max-age` must be ≥ 31536000 s (one year); CSP containing `'unsafe-inline'`/`'unsafe-eval'` is a medium-severity weakness even when the header exists; `object-src 'none'` should be present. Extend with `Referrer-Policy` (`unsafe-url` leaks full query paths), `Permissions-Policy`, and wildcard-scheme checks in CSP sources.

## Step 2 — Query OSV.dev Directly From Lockfiles
Instead of uploading private repositories to a SaaS scanner, parse `(ecosystem, name, version)` tuples locally from `package-lock.json`, `requirements.txt`, `Cargo.toml` or `go.mod`, and query the open [OSV batch API](https://api.osv.dev) — only public package coordinates leave the machine:

```bash
curl -s https://api.osv.dev/v1/querybatch \
  -H 'Content-Type: application/json' \
  -d '{"queries":[{"package":{"name":"lodash","ecosystem":"npm"},"version":"4.17.20"}]}'
```

This is the same backend `osv-scanner` uses, so results are comparable to local tooling; batching keeps request counts low for large lockfiles. For DNS/mail posture, SPF/DMARC/CAA records can be checked with plain `dig` against your domain — no SaaS required.

## Step 3 — Screen NDAs and Vendor Contracts Locally Before Signing
Founders and freelancers often receive NDAs containing unilateral indemnification, perpetual non-competes, or broad rights granting the counterparty training rights on uploaded materials. The zero-upload approach: run deterministic phrase + clause risk scoring in local memory (e.g. a browser tab) to flag those sections before signing — without sending confidential PDFs to third-party wrappers.

## Checklist
1. TLS chain and certificate validity (SSL Labs or `openssl s_client`).
2. HSTS present with `max-age >= 31536000` (add `includeSubDomains` / `preload` where appropriate).
3. CSP present, no `'unsafe-inline'`/`'unsafe-eval'`, `object-src 'none'`, no wildcard schemes.
4. `Referrer-Policy` not set to `unsafe-url`.
5. SPF/DMARC/CAA records correct (`dig TXT`).
6. Lockfile dependencies queried against OSV (batch API or local `osv-scanner`).
7. Any vendor NDA screened locally for indemnification / non-compete / training-rights clauses before signature.

## References
- [Auditing TLS/CSP Security Headers, OSV.dev Dependency CVEs, and NDA Red Flags Without SaaS Uploads (DEV.to)](https://dev.to/karanyadav97/auditing-tlscsp-security-headers-osvdev-dependency-cves-and-nda-red-flags-without-saas-uploads-1hml)
- [OSV.dev documentation](https://google.github.io/osv.dev/)

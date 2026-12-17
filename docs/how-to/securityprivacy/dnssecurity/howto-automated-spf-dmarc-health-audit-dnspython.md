---
title: Automated SPF & DMARC Health Audits with dnspython (Corrected, Tested Code)
diataxis: How-to Guide
domain: security-privacy
topic: dns-security
source: DEV.to Tech News
source_url: https://dev.to/dev8888/stop-guessing-automated-spf-dmarc-health-audits-with-dnspython-39p2
date: 2026-12-17
keywords:
- knowledge-base
- dns-security
- security-privacy
- how-to
---
# Automated SPF & DMARC Health Audits with dnspython (Corrected, Tested Code)

**Goal:** replace the one-off `dig` check with a continuous, programmatic audit of SPF and DMARC records for every domain you send mail from — catching missing records, weak policies, and silent drift when providers rotate IPs.

**Why continuous:** DNS records change without anyone telling you. A removed include, a flipped DMARC policy, or a syntax error discovered only after deliverability collapses is an outage you could have alerted on. The pattern below runs the same check at domain onboarding, on a 24h cron, and on demand via an API endpoint.

![SPF/DMARC audit flow](spf-dmarc-audit-flow.svg)

## Steps

### 1. Install dnspython

```bash
uv pip install dnspython   # or: pip install dnspython
```

### 2. The audit function

This is the article's pattern with **three corrections** (see "Bugs in the original" below) and a `~all` nuance. Verified live against `google.com` and `1password.com` with Python 3.14 + dnspython:

```python
import dns.resolver
import dns.exception
import re

def audit_dns_health(domain: str) -> dict:
    """Audit SPF and DMARC for a domain; returns {'spf','dmarc','overall'} statuses."""
    result = {
        "domain": domain,
        "spf":   {"status": "unknown", "record": None, "error": None},
        "dmarc": {"status": "unknown", "record": None, "error": None},
        "overall": "fail",
    }

    # --- SPF ---
    try:
        answers = dns.resolver.resolve(domain, "TXT", lifetime=5)
        spf_found = False
        for rdata in answers:
            for string in rdata.strings:                      # multiple TXT records: iterate ALL
                s = string.decode("utf-8") if isinstance(string, bytes) else string
                if s.lower().startswith("v=spf1"):            # DNS is case-insensitive, Python isn't
                    spf_found = True
                    result["spf"]["record"] = s
                    # Terminator decides the policy: -all hard, ~all soft, +all = open relay
                    if re.search(r"(-all|\+all)$", s):
                        result["spf"]["status"] = "pass"
                    elif s.endswith("~all"):
                        result["spf"]["status"] = "pass"      # soft fail is a legitimate choice
                        result["spf"]["error"] = "~all (soft fail) — consider -all if all senders are listed"
                    else:
                        result["spf"]["status"] = "warning"
                        result["spf"]["error"] = "No explicit -all/~all/+all terminator"
                    break
            if spf_found:
                break
        if not spf_found:
            result["spf"]["status"] = "fail"
            result["spf"]["error"] = "No SPF record found"
    except dns.resolver.NoAnswer:
        result["spf"]["status"] = "fail"
        result["spf"]["error"] = "No TXT record returned"
    except dns.exception.DNSException as e:
        result["spf"]["status"] = "error"
        result["spf"]["error"] = str(e)

    # --- DMARC ---
    try:
        answers = dns.resolver.resolve(f"_dmarc.{domain}", "TXT", lifetime=5)
        dmarc_found = False
        for rdata in answers:
            for string in rdata.strings:
                s = string.decode("utf-8") if isinstance(string, bytes) else string
                if s.lower().startswith("v=dmarc1"):
                    dmarc_found = True
                    result["dmarc"]["record"] = s
                    if "p=reject" in s:
                        result["dmarc"]["status"] = "pass"
                    elif "p=quarantine" in s:
                        result["dmarc"]["status"] = "pass"
                        result["dmarc"]["error"] = "p=quarantine — consider graduating to reject"
                    else:
                        result["dmarc"]["status"] = "warning"
                        result["dmarc"]["error"] = "DMARC policy is 'none' (monitoring only)"
                    break
            if dmarc_found:
                break
        if not dmarc_found:
            result["dmarc"]["status"] = "fail"
            result["dmarc"]["error"] = "No DMARC record found"
    except dns.resolver.NoAnswer:
        result["dmarc"]["status"] = "fail"
        result["dmarc"]["error"] = "No TXT record returned for _dmarc"
    except dns.exception.DNSException as e:
        result["dmarc"]["status"] = "error"
        result["dmarc"]["error"] = str(e)

    # --- Aggregate ---
    ok = {"pass", "pass"}
    if {result["spf"]["status"], result["dmarc"]["status"]} == ok:
        result["overall"] = "pass"
    elif result["spf"]["status"] in ("pass", "warning") and result["dmarc"]["status"] in ("pass", "warning"):
        result["overall"] = "warning"
    else:
        result["overall"] = "fail"
    return result
```

### 3. Wire it into your operational loop

Expose it as a REST endpoint (e.g. `GET /api/accounts/dns-health`) returning the structured dict, and invoke it:

1. **On domain onboarding** — refuse to send mail from a domain that fails.
2. **Every 24h via cron / background task** — alert on any transition to `warning`/`fail`.
3. **On demand** — a "Check DNS" button in the UI.

Structured output keeps dashboards trivial (green/yellow/red):

```json
{
  "domain": "example.com",
  "spf":   {"status": "pass", "record": "v=spf1 include:_spf.google.com -all", "error": null},
  "dmarc": {"status": "warning", "record": "v=DMARC1; p=none; rua=mailto:dmarc@example.com", "error": "DMARC policy is 'none'"},
  "overall": "warning"
}
```

## Verified live output (2026-12-17)

```json
{
  "domain": "1password.com",
  "spf":   {"status": "pass", "record": "v=spf1 include:_spf.google.com include:_spf.qualtrics.com include:amazonses.com include:mail.zendesk.com ... ~all", "error": "~all (soft fail) — consider -all if all senders are listed"},
  "dmarc": {"status": "pass", "record": "v=DMARC1; p=quarantine; sp=reject; rua=mailto:dmarc-reports@1password.com; ... pct=100; fo=1;", "error": "p=quarantine — consider graduating to reject"},
  "overall": "pass"
}
```

`google.com` likewise publishes `v=spf1 include:_spf.google.com ~all` — which the original article's rule flags as a failure. Big senders deliberately use `~all` because include lists can lag newly onboarded SaaS senders; treat `~all` as an advisory, not a fail.

## Bugs in the original (fixed above)

1. **Wrong field on the no-SPF path:** the article's code sets `result["dmarc"]["error"] = "No SPF record found"` inside the *SPF* branch — the failure lands in the wrong bucket and `spf.error` stays `None`.
2. **No timeout:** `dns.resolver.resolve()` without `lifetime=` can hang indefinitely; pass `lifetime=5` (or use a custom `dns.resolver.Resolver` with `timeout`/`lifetime`).
3. **`string.decode('utf-8')` unguarded:** modern dnspython returns `str` from `rdata.strings`, so the article's code raises `AttributeError` on current versions — guard with `isinstance(string, bytes)`.
4. **Case-sensitive prefix match:** comparing against `"v=spf1"`/`"v=DMARC1"` misses records with different casing; lowercase first.

## Pitfalls & extensions

- **Multiple TXT records:** a domain can return many; you must iterate all strings until one starts with `v=spf1` / `v=DMARC1` (a DMARC record also requires exactly one record at `_dmarc.<domain>` per RFC 7489 — multiple = invalid).
- **Resolver consistency:** dnspython uses the system resolver; in containers pin a resolver (e.g. `resolver.nameservers = ["8.8.8.8"]`) so audit results don't vary with the host's `/etc/resolv.conf`.
- **Go deeper:** also audit MX records and **RFC 7505 Null MX (`.`)** (signals "no inbound mail expected"), and DKIM selectors if you control DNS. For full DMARC enforcement scoring, check `sp=`, `pct=`, and `rua=` presence, not just `p=`.
- **Scale:** batch domains with `ThreadPoolExecutor` around `dns.resolver.resolve(..., lifetime=5)`; one hung domain must not stall the sweep.

## References

- [Stop Guessing: Automated SPF & DMARC Health Audits with dnspython — DEV.to, 2026-12-17](https://dev.to/dev8888/stop-guessing-automated-spf-dmarc-health-audits-with-dnspython-39p2)
- [OutboundOS — the MIT-licensed repo the pattern comes from](https://github.com/ansh1325/OutboundOS)
- [dnspython documentation](https://www.dnspython.org/)
- [RFC 7489 — Domain-based Message Authentication, Reporting, and Conformance (DMARC)](https://www.rfc-editor.org/rfc/rfc7489)
- [RFC 7505 — A "Null" Mail Exchanger (Null MX) DNS Resource Record](https://www.rfc-editor.org/rfc/rfc7505)

## See also

- `explanation-dns-security-benchmark-dmarc-caa-gaps.md` — why 112-vendor audits still find SPF/DMARC gaps: the compliance-checkbox paradox this howto's automation exists to break.

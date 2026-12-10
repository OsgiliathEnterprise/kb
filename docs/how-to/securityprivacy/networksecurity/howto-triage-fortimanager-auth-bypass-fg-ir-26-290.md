---
title: Triage and Mitigate the Exploited FortiManager/FortiAnalyzer Auth Bypass (CVE-2026-147577,
  FG-IR-26-290, CVSS 9.6)
diataxis: How-to Guide
domain: security-privacy
topic: network-security
source: HackerNews
source_url: https://www.fortiguard.com/psirt/FG-IR-26-290
date: 2026-12-10
keywords:
- knowledge-base
- network-security
- security-privacy
- how-to
---
# Triage and Mitigate the Exploited FortiManager/FortiAnalyzer Auth Bypass (CVE-2026-147577, FG-IR-26-290, CVSS 9.6)

On 2026-12-09 Fortinet PSIRT published **FG-IR-26-290** (tracked as **CVE-2026-147577**): an improper authentication flaw (**CWE-287**, CVSSv3 **9.6**) in the administrative interface of **FortiManager and FortiAnalyzer**. The flaw was discovered and reported internally by Theo Leleu of the Fortinet Product Security team. An **unauthenticated** attacker can execute unauthorized code or commands via **crafted HTTP/HTTPS requests**. Fortinet confirms the bug was **exploited in the wild on FortiManager**, and there is **no virtual patch** — so patching and access restriction are the only defenses.

Triage flow:

![FortiManager triage flow](howto-triage-fortimanager-auth-bypass-fg-ir-26-290.svg)

## Step 1 — Establish exposure (version check)

| Product | Affected | Fixed |
|---|---|---|
| FortiManager / FortiAnalyzer (and Cloud) 8.0 | 8.0.1 – 8.0.2 | **8.0.3+** |
| FortiManager / FortiAnalyzer (and Cloud) 7.6 | 7.6.8 | **7.6.9+** |
| 7.4 and 7.2 lines | Not affected | — |

Any reachable admin interface (HTTP/HTTPS) on an affected build is exposed. Prioritize devices with administrative access enabled on Internet-facing interfaces.

## Step 2 — Hunt for compromise (IOCs from the advisory)

Exploited-in-the-wild indicators:

- **Source IPs**: `166.88.100.226`, `13.193.195.208`, `96.126.191.254`, `107.149.105.246`
- **Dropped file**: `/tmp/a_auth_keys.bak`

Check for the dropped file directly on the appliance:

```
diagnose system filesystem list tmp
```

Review administrative access logs for the IOC IPs. Because exploitation yields code execution, treat any hit as a full compromise scenario: rotate admin credentials/API tokens, and assume persistence until proven otherwise. Cross-check logs from outside the device (syslog server, upstream firewall) since an attacker with code execution can tamper with local evidence.

## Step 3 — Remediate

1. **Upgrade** to FortiManager/FortiAnalyzer **8.0.3+** or **7.6.9+** (the only true fix).
2. If you cannot patch immediately, restrict admin access:

**Option A — local-in-policy whitelist** (accept only admin source IPs on 443):

```
config system local-in-policy
    edit 1
        set action accept
        set dport 443
        set src <admin-ip-1> <admin-ip-2>
    next
    edit 2
        set action deny
        set dport 443
    next
end
```

**Option B — trusted hosts for ALL administrators.** Set the trusted-host list on every admin account. Critical caveat from the advisory: **if even one administrator is left unrestricted, the unit still accepts admin access from any host** on interfaces with administrative access enabled — the whitelist is only as strong as the weakest admin account.

**Option C — disable the HTTP/HTTPS admin interface** entirely on affected units.

## Why this matters operationally

FortiManager is a **fleet-management plane**: it holds credentials and device configs for every managed FortiGate. One unauthenticated RCE on the manager is effectively a credential-harvesting and mass-reconfiguration primitive for the entire firewall estate — hence treat this as a network-wide incident class, not a single-box patch. This mirrors the incident-response framing in the KB's email/web entry-point hardening guide: management-plane interfaces belong on an allow-listed management network, never on the data plane.

## References

- Fortinet PSIRT advisory FG-IR-26-290 (initial publication 2026-12-09): [https://www.fortiguard.com/psirt/FG-IR-26-290](https://www.fortiguard.com/psirt/FG-IR-26-290)

---
title: 'Troomi: Systemic Broken Object-Level Authorization in a Device API'
diataxis: Explanation
domain: security-privacy
topic: web-security
source: HackerNews
source_url: https://pentester.ca/blog/troomi
date: 2026-12-29
keywords:
- knowledge-base
- web-security
- security-privacy
- explanations
---
# Troomi: Systemic Broken Object-Level Authorization in a Device API

A security researcher reported that the Troomi parent-portal API relied on authentication tokens without consistently verifying that the token belonged to the user or device being requested. This is **Broken Object-Level Authorization (BOLA)**: a valid session does not imply permission for every object ID.

The report describes sequential integer device and user IDs and missing ownership checks across many endpoints. Depending on the endpoint, an authenticated user could read or modify another customer's account, device settings, contacts, call logs, or application configuration. The author also describes a role-update path that could elevate privileges and access an administrative dashboard.

![Authentication without object ownership checks enables cross-tenant API access](troomi-bola-authorization-chain.svg)

## Why this is systemic rather than a single endpoint bug

The important design failure is the absence of a consistent object-authorization layer:

- possession of a valid token was treated as sufficient for many object operations;
- predictable identifiers made objects easy to enumerate;
- read and write endpoints did not consistently bind the requested object to the authenticated principal;
- role and device-administration functions were reachable without an adequate server-side authorization check.

The potential impact was therefore much broader than one data leak: cross-account data access, device control, privilege escalation, and modification of content distributed to devices.

## Disclosure and current-status caveat

The article is a retrospective disclosure about findings reported beginning in December 2025. It includes a timeline of researcher/vendor contact and says the author later observed that the endpoints appeared to validate ownership. That observation is **not independent verification in this KB run**; check the current vendor posture and any official advisory before treating the issue as remediated.

The disclosure also highlights process failures: delayed remediation, lack of a clear vulnerability-reporting channel, and no user notification. A vendor should provide `security.txt`, a vulnerability disclosure program, and a documented notification process.

## Defensive requirements

1. Perform server-side object-level authorization on every read and write, not only at login.
2. Bind device, user, and role objects to the authenticated principal and tenant before every operation.
3. Use least-privilege roles and separate administrative authorization from ordinary user sessions.
4. Avoid predictable identifiers as a substitute for authorization; unguessable IDs reduce enumeration but do not replace ownership checks.
5. Add rate limiting, audit logs, and anomaly detection for enumeration and mass access.
6. Test with direct-object requests, cross-tenant IDs, role changes, and negative controls.
7. Publish a vulnerability-reporting channel and disclose material user impact.

## References

- [Original Troomi security retrospective](https://pentester.ca/blog/troomi)
- [OWASP API Security: Broken Object Level Authorization](https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/)
- [OWASP API Security Top 10](https://owasp.org/API-Security/editions/2023/en/0x10-api-security-top-10/)

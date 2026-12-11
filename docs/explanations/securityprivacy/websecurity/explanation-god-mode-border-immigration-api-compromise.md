---
title: 'God Mode at the Border: How Client-Side Trust and Unauthenticated APIs Exposed
  Six National Immigration Systems'
diataxis: Explanation
domain: security-privacy
topic: web-security
source: HackerNews
source_url: https://eaton-works.com/2026/12/10/god-mode-at-the-border/
date: '2026-12-11'
keywords:
- knowledge-base
- web-security
- security-privacy
- explanations
---
# God Mode at the Border: Client-Side Trust and Unauthenticated APIs Exposed Six National Immigration Systems

Eaton Wu's Black Hat Europe 2026 disclosure (Dec 10, 2026) — "my biggest vulnerability
disclosure yet" — documents over a year of research in which **API vulnerabilities gave a
single researcher control over the borders of multiple countries**. All vulnerabilities are
now fixed. The technical value of the post is its catalog of **how weak the access-control
layer was** on systems holding millions of citizens' and travelers' records.

![God Mode at the Border attack path](diagram-god-mode-border-attack-path.svg)

## Scope of exposure

| Country | System | Impact |
| --- | --- | --- |
| Nigeria | International passport backoffice | 830k applications across 54 embassies; approve/deny |
| Nigeria | Domestic passport backoffice | 2.47M applications; fee/refund control |
| Nigeria | Newworks backoffice/config | 404k visas, 304k e-visas, 262k visa-on-arrival; global fee + embassy config |
| Nigeria | **BMIS** (Border Management Information System) | Watchlist (1,278), real-time traveler list, 5M Advance Passenger Info records, deportations, investigations, eGates |
| Ethiopia | e-visa admin portal | 1.3M applications; change visa fees and validity |
| Fiji | ImmiHub | 24k visa/permit applications incl. minors' data |
| Sri Lanka | RCMS | Manage readmission/deportation cases for 40k individuals |
| Zambia | ZIMS | Search passport/traveler DB by name |
| Ghana | eCIMS visa admin | Up to 1.5M visa applications; admin passwords **unsalted MD5** |

## The vulnerability classes

**1. Client-side authorization is no authorization (Keycloak backdoor).** The Nigerian
international passport backoffice is an Angular SPA behind a Keycloak login that nobody can
register for. The researcher registered on the *consumer* portal (same Keycloak, tokens stored
as cookies), then **patched the client-side JavaScript**: replacing the token-validation
failure path with the success path, hardcoding the roles array the backoffice expects, and
stubbing the user-profile loader. The server accepted the resulting session — the SPA's role
and token checks were the only gate. Same codebase → same bug for the domestic backoffice
(only role names needed tweaking).

**2. Unauthenticated APIs behind "looks encrypted" responses (BMIS).** A `get traveler` API
returned a blob of AES-encrypted data **without any auth error**. Reusing the app's own
decryptor via a DevTools breakpoint proved it returned real traveler records. Then the login
handler was patched client-side — *treat any response code as success, inject dummy user +
token* — yielding a fully working "login" with arbitrary credentials into the border command
centre. The system was described as a newly launched, apparently AI-generated ("vibe-coded")
system.

**3. Broken Object/Function Level Authorization (BOLA/BFLA) as a pattern.** Visa search by
arbitrary name (Zambia), bulk application visibility (Fiji), full vetting queues per processing
office (Nigeria), and admin functions such as changing visa fees/validity (Ethiopia) or
suspending embassies (Nigeria config) were reachable without proper server-side checks.

**4. Weak credential storage.** Ghana's eCIMS stored admin passwords as **unsalted MD5**.

**5. OSINT-reachable admin surfaces.** The first target was found with a **Bing search for
"backoffice admin login"** (Bing indexes far more private sites than Google); other systems
came from **subdomain enumeration** and **port scanning** (an open registration page led to the
passport production dashboard; an unauthenticated PowerBI e-visa report was reached by
**suspending a login redirect in Burp**).

## Disclosure reality

- CERTs in Fiji, Sri Lanka, Zambia and Ghana were **unresponsive**; escalation went to
  **contractor-company developers** found in JS bundles, LinkedIn, or public contact pages —
  fixes landed within days once humans were reachable.
- One critical Fiji issue took **8 months** (CERT underfunded). The researcher notes this was
  pre-AI work: "AI now makes hacking like this possible in 1 day with little human effort."

## Lessons

1. **Server-side enforcement only**: token validity, role membership, and object ownership must
   be verified on every API call — every vulnerability here collapses once client-side checks
   are bypassed.
2. **Most of these systems should never be on the open internet**; admin/backoffice planes
   belong behind VPN/zero-trust gateways.
3. **OSINT is the front door**: search engines, subdomain enum, port scans, and JS bundles
   should be treated as adversary reconnaissance surfaces in threat modeling.
4. **Vendor accountability**: national-security-critical systems were built by many contractors
   with basic OWASP Top 10 failures — procurement must require security review.

## Related

- [[Kestra CVE-2026-49869 — Suffix-Match Authentication Bypass Leading to Unauthenticated RCE]](explanation-kestra-cve-2026-49869-suffix-match-auth-bypass.md)
- [Feature Flags Are Not Authorization](explanation-feature-flags-are-not-authorization.md)
- [ABSENTIA — Detecting Broken Access Control in Web Apps with LLM Agents](../../../how-to/securityprivacy/websecurity/howto-absentia-broken-access-control-detection.md)

## References

- [Eaton Works — God Mode at the Border (full disclosure)](https://eaton-works.com/2026/12/10/god-mode-at-the-border/)
- [Black Hat Europe 2026 briefing listing](https://blackhat.com/europe/briefings/schedule/?track[]=application-security-offense#god-mode-at-the-border-compromising-global-passport-visa-and-immigration-systems-56153)

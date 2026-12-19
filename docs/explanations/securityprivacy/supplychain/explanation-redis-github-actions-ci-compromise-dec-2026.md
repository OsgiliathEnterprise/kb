---
title: 'The December 2026 Redis CI/CD Compromise: Malicious GitHub Actions Workflows,
  Signing-Key Rotation, and 26 Exposed Backups'
diataxis: Explanation
domain: security-privacy
topic: supply-chain
source: HackerNews
source_url: https://redis.io/blog/security-incident-redis-development-systems-122026/
date: 2026-12-17
keywords:
- knowledge-base
- supply-chain
- security-privacy
- explanations
---
# The December 2026 Redis CI/CD Compromise: Malicious GitHub Actions Workflows, Signing-Key Rotation, and 26 Exposed Backups

On 2026-12-16 Redis published a detailed incident report: an attacker used **compromised GitHub tokens to inject malicious workflows into public and internal Redis repositories**, ran unauthorized code on build and test systems via GitHub Actions, and **exfiltrated 8.4 MB of backup data from 26 entry-level Redis databases** (third-party-managed tier only). It is a clean case study of a CI/CD compromise where the distribution pipeline survived — and of what an honest, staged disclosure looks like.

![Redis incident kill chain](redis-ci-incident.svg)

## Timeline

| Date | Event |
|---|---|
| Dec 13 | Attacker gains access to a **test-results management service**; same day, a compromised access key lets them read stored credentials |
| Dec 14 | Attacker uses stolen **GitHub tokens** to add malicious workflows to public + internal repos; GitHub Actions runs attacker code on build/test systems; tokens revoked the same day |
| Dec 14 | 8.4 MB of backups pulled from **26 entry-level databases** in Redis-managed third-party storage |
| Dec 15 | GitHub Actions disabled across **208 repositories** in the incident inventory |
| Dec 16 | Public disclosure; APT signing key replaced, **separate APT/RPM signing keys** created, signing moved into **AWS KMS** so private keys never live in GitHub Actions; APT metadata and RPMs at `packages.redis.io` re-signed |

## What the malicious workflows did

- **Internal repos:** exposed credentials in **job output** and, in some repos, **wrote them to files** — the classic Actions-logging leak vector. Redis identified affected credentials from GitHub audit logs.
- **Public repos (9 total, incl. Redis Search, RedisJSON, Redis Time Series for Redis 8 / Redis Stack):** workflows designed to leak credentials through job logs or **files committed to temporary branches**. Redis reviewed audit records for **deleted runs** and rotated at-risk credentials.
- **Third-party analysis** (Aikido, Aviatrix, The Hacker News) reports two Redis **engineer GitHub accounts were hijacked**, with the Linux **package-signing key** and AWS/AI-service secrets likely exposed via job outputs — consistent with Redis's confirmation that release signing keys were rotated.

## What was verified clean (and what wasn't)

- **Packages/container images:** no tampering found in distribution logs or Docker Hub activity (reviewed through Dec 15, 04:55 UTC) for `redis`/`redislabs` orgs; release review still ongoing.
- **Distribution storage:** attacker *read* files; Dec 14 audit records show **no writes or deletions**.
- **Redis Cloud Terraform provider v2.21.0** (published Dec 14): audit confirmed the malicious workflow was never pushed to that repo; source/build-record verification still pending.
- **Credential review scope:** cloud access keys, **AI service credentials**, and the **crates.io publishing token for `jsonpath_rs`**.

## Response actions worth copying

1. **Rotate and split signing keys:** one key per artifact type (APT vs RPM) instead of one shared Redis Open Source key.
2. **Move signing out of CI:** signatures now generated in **AWS KMS**, keeping private signing keys out of GitHub Actions runners entirely — the runner can request a signature but cannot exfiltrate the key.
3. **Re-sign and re-publish** existing repository metadata/packages rather than waiting for the next release.
4. **Disable Actions fleet-wide** across the incident inventory (208 repos), not just the repos with found malware.
5. **Replace GitHub App keys used for releases** (JSON, Time Series, Bloom) and verify each app has exactly one registered key.

## User impact and required action

- **If you install/update Redis from `packages.redis.io`: remove the old APT/RPM signing key and configure the replacement before the next install or update** — otherwise signature verification fails or, worse, admins disable verification.
- Keep **APT signature verification enabled**; version-pinned or air-gapped installs should confirm the new key fingerprint against Redis docs.
- The 26 affected database owners were contacted directly; no other Redis Cloud tier was affected; no official client libraries were impacted.

## How this compares to the 1Password November 2026 incident

Both began with a **compromised GitHub identity** reaching CI. The difference is what the architecture assumed: 1Password's zero-knowledge vault meant backend compromise could never reach key material (see [[explanation-1password-nov-2026-backend-github-incident]]), while Redis's exposure was bounded by **where signing keys and secrets lived** — which is precisely why the KMS relocation is the durable fix. The general principle — CI runners are untrusted code execution environments, so long-lived private keys must not sit inside them — is the core of [[explanation-checksum-vs-signature-trusted-reference]] and the SLSA/provenance argument in [[explanation-slsa-in-toto-provenance-trust]].

## Detection ideas

- Alert on **workflow file additions in a single commit** to repos where admins don't normally push (`[GitHub] workflow added by unexpected actor`).
- Treat **credential-shaped strings in Actions logs or committed files** as a red-team IOC; audit *deleted* workflow runs, not just existing ones.
- Track **GitHub App key registrations**: more than one active key per app, or a key added outside the release automation window, is anomalous.
- Watch package repos for **re-signed metadata** — legitimate key rotation should always ship with an out-of-band instructions post (as Redis did).

## References

- [Redis: Security Incident — Update on Redis development systems and software releases](https://redis.io/blog/security-incident-redis-development-systems-122026/)
- [Aikido: Compromised Redis CI/CD environment puts Redis Stack users at risk](https://www.aikido.dev/blog/redis-github-accounts-compromised)
- [Aviatrix: Redis GitHub supply-chain attack 2026 — signing key exposure & CI intrusion](https://aviatrix.ai/threat-research-center/two-redis-engineers-github-accounts-hijacked-linux-package-signing-key-2026/)
- [The Hacker News: Two Redis engineers' GitHub accounts hijacked](https://thehackernews.com/2026/12/two-redis-engineers-github-accounts.html)
- [Redis APT install instructions](https://redis.io/docs/latest/operate/oss_and_stack/install/install-stack/apt/)
- [Redis RPM install instructions](https://redis.io/docs/latest/operate/oss_and_stack/install/install-stack/rpm/)

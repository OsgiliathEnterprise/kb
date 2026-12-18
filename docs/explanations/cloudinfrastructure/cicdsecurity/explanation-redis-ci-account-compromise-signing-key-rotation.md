---
title: Redis December 2026 CI Compromise — Hijacked GitHub Accounts, toJSON(secrets)
  Dumping, and Signing-Key Rotation
diataxis: Explanation
domain: cloud-infrastructure
topic: ci-cd-security
source: HackerNews
source_url: https://knoxcall.com/blog/article/redis-github-breach-package-signing-key
date: 2026-12-18
keywords:
- knowledge-base
- ci-cd-security
- cloud-infrastructure
- explanations
---
# Redis December 2026 CI Compromise — Hijacked GitHub Accounts, toJSON(secrets) Dumping, and Signing-Key Rotation

On December 16, 2026 Redis confirmed that **stolen GitHub credentials — not a leaked repo key** — let an attacker push secret-dumping CI workflows into its build pipelines. Two engineers' GitHub accounts were used, and one compromised build environment held the **private key that signs the Redis APT repository** (`packages.redis.io`), the key every Debian/Ubuntu box checks when installing Redis. This note explains the attack chain, why hijacked *accounts* are a structurally different threat than leaked *keys*, and what to check in your own pipelines.

## Confirmed timeline

| When | What |
| --- | --- |
| Dec 13 | Attacker compromised a **third-party test-results service** Redis uses and read credentials stored there |
| Dec 14, 18:45–19:00 UTC | Using stolen tokens for two engineers' GitHub accounts: **27 commits across ≥9 public repos** (incl. RediSearch, RedisJSON, RedisTimeSeries) — one probe workflow running `echo hi`, then 26 secret-dumping payloads. Branches deleted after each push |
| Dec 15 | Redis disabled GitHub Actions across **208 repositories** during review |
| Dec 16 | CISO statement published; at 18:00 UTC the Open Source signing key was replaced with **separate APT and RPM keys generated in AWS KMS** — private material no longer lives inside a CI runner; APT metadata and RPM packages re-signed |
| Dec 17 | Downstream breakage: pinned old key caused `apt-get update` **NO_PUBKEY** failures in unrelated projects' Docker builds and CI |

Also exfiltrated: backup data from **26 entry-level customer databases, 8.4 MB total**, per Redis's own disclosure. The full exposure list grew repo by repo as researchers audited job logs: AWS/EC2 credentials, GitHub App private keys, AI API tokens, a crates.io publishing token, and the APT-signing-key environment.

## The technique: `toJSON(secrets)`

The malicious jobs used GitHub Actions' `toJSON(secrets)` expression, which **serializes every secret available to the job into one string** — a dump-everything approach, not a targeted pull. The first workflow version printed the dump straight into the job log. That is why the blast radius is broad: anything the job could reach was in scope, and nothing in a secret scanner catches it because there is no secret sitting in a diff.

## Why hijacked accounts are a different problem than a leaked key

A leaked API key has one fix: rotate it. Two engineers with legitimate push access is a different shape of problem — the attacker **inherits whatever the human was trusted to do**: target a specific repo, time the push for a low-traffic window, delete the branch afterward, and look like a normal commit for a few minutes. The assumption that failed: *a build environment can hold a signing key and be reachable by ordinary engineer credentials at the same time.* Redis did not confirm the signing key was copied out, but rotated anyway — the correct call when you cannot prove a key wasn't read. Note the residual risk: no tampered release was found (no modified package, client library, or container image), but that rests on log review, not a cryptographic guarantee — a bad artifact signed with a compromised key looks legitimate to every downstream check.

## A pattern, not an isolated event

Third CI compromise at a major vendor in December 2026 alone:

1. **HashiCorp (Dec 5)** — two GitHub *bot* accounts hijacked, secret-stealing workflows pushed into a dozen repos (Vault, Consul, Packer); HCP Terraform suspended days later (see [HCSEC-2026-64 note](explanation-hcsec-2026-64-hashicorp-ci-bot-compromise.md)).
2. **bex-co/bex (Dec 15)** — production credentials and Kubernetes secrets written straight into public Actions logs, with no outbound network call needed.
3. **Redis (Dec 14)** — this incident.

Three unrelated projects, three entry points, the same end state: a CI job with write access to a secret an attacker wanted.

## What to check now

- **Redis users:** if you install from `packages.redis.io`, remove the old signing key and add the replacement APT/RPM key from Redis's updated docs before your next `apt-get update`/`yum` install. A `NO_PUBKEY` failure on a Redis package source is the old key, not a broken mirror.
- **Workflow audit:** grep your workflows for `toJSON(secrets)`, wildcard secret dumps, or similarly broad scoping in workflows triggered by branch push rather than a protected environment.
- **Access scoping:** verify CI write access is scoped per-repo and per-job; a single human account should not be able to push a workflow that reaches every secret in the organization.
- **Key custody:** signing keys belong in a KMS/HSM (as Redis moved them), never on a runner reachable by ordinary engineer credentials.
- **Account hardening:** phishing-resistant MFA on every account with CI write access; the entry point here was a third-party SaaS holding stored credentials.

## Caveat on sourcing

The primary article analyzed here is from a security vendor (KnoxCall) and mixes in product promotion; the timeline, key rotation, and remediation facts were cross-checked against Redis's official incident statement and multiple independent write-ups (listed below).

![Redis CI attack chain](redis-ci-attack-chain.svg)

Related: Isolate CI build environments, OWASP Top 10 CI/CD risks, [HashiCorp CI bot compromise](explanation-hcsec-2026-64-hashicorp-ci-bot-compromise.md).

## References

- [Redis official incident statement — Security Incident: Redis development systems](https://redis.io/blog/security-incident-december-2026/)
- [KnoxCall breach report with confirmed timeline](https://knoxcall.com/blog/article/redis-github-breach-package-signing-key)
- [SOCRadar — Redis GitHub breach CI secrets timeline](https://socradar.io/blog/redis-github-breach-ci-secrets/)
- [Aikido — Compromised Redis CI/CD environment puts Redis Stack users at risk](https://www.aikido.dev/blog/redis-github-accounts-compromised)
- [Phoenix Security — Redis CI compromise analysis](https://phoenix.security/redis-ci-compromise-2026-12-github-actions-signing-key/)
- [The Hacker News — Two Redis engineers' GitHub accounts hijacked](https://thehackernews.com/2026/12/two-redis-engineers-github-accounts.html)

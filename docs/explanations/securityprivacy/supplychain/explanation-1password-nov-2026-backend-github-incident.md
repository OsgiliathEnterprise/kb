---
title: 'The 1Password November 2026 Backend Incident: Fraudulent Interview to Production
  Deployment, and Why the Vault Survived'
diataxis: Explanation
domain: security-privacy
topic: supply-chain
source: HackerNews
source_url: https://1password.com/blog/security-incident-technical-analysis-nov-2026
date: 2026-12-17
keywords:
- knowledge-base
- supply-chain
- security-privacy
- explanations
---
# The 1Password November 2026 Backend Incident: Fraudulent Interview to Production Deployment, and Why the Vault Survived

On 2026-11-19 1Password began investigating indications that an attacker had gained access to an **employee's corporate GitHub account**. The attacker used it to read private source repositories and to **push malicious code to backend services**, which then downloaded administrative (non-vault) customer data. The disclosure was published 2026-11-25; the **full technical analysis landed 2026-12-17** and is the basis of this note. The headline outcome — vault contents and the keys protecting them were never reachable — is a working demonstration of a zero-knowledge architecture under a real backend compromise.

![Incident attack-chain diagram](1password-nov-2026-attack-chain.svg)

## The full attack chain (from the technical analysis)

The report reconstructs a nine-stage chain, executed almost entirely from a single UK-hosted IP (`45[.]155[.]39[.]82`), with strong signals of **AI-assisted execution** (see Threat profile below).

| Stage | Time (UTC) | What happened |
|---|---|---|
| 0 — Fraudulent interview | Nov 14 | A fake "recruiter" on LinkedIn (large European fintech, backend role) had a developer run a "live coding challenge" repo on their **personal PC**. Malicious code in the repo pivoted over an **established SSH connection** to the developer's corporate Linux device, which ran only **partial security tooling**. There it stole the developer's **GitHub CLI OAuth token**. |
| 1 — Permission discovery & repo collection | Nov 17 20:35 | Token scopes: `gist, read:org, read:packages, repo, workflow`. Recon via `GET /user`, `/user/orgs`, `/organizations/{org_id}/repos?type=private` with tool-like user agents (`credential-audit/1.0`, `repo-inventory/1.0`). First `git clone`s within **9 minutes** of initial access. |
| 2 — Testing credentials in files | Nov 19 04:23 | A **hard-coded AWS access key** found in a cloned repo (limited perms — one non-production bucket listing only; every other call `AccessDenied`/`UnauthorizedOperation`). |
| 3 — Target list & defense evasion | Nov 19 12:31 | `GET /repositories/{id}/environments`, `.../environments/{env}/secrets`, `.../actions/secrets`, `.../actions/workflows`, then **rulesets read first** (`/rulesets`, `/rulesets/{id}`) so the attacker could avoid protected branches/tags and keep failed attempts out of logs. |
| 4 — Secrets stealing via poisoned pipeline | Nov 19 13:40 | Three steps: (1) read the target `deploy.yml`; (2) `POST /git/refs` to create branch `audit-<repo>-<number>` (branch protection covered only main/release) and `PUT .../workflows/{existing}.yaml` replacing it with a version that **encoded the workflow's secrets and printed them to the job log** — GitHub's log masking does not detect *encoded* secrets. Triggered via `workflow_dispatch` or, for PR-only workflows, a PR from the **same repo** (trusted, unlike a fork); (3) poll runs and download the log archive. |
| 5 — Stolen secrets leveraged | Nov 19 13:40–13:55 | Two AWS keys: useless (only `sts:GetCallerIdentity` / one `sts:AssumeRole` read-role succeeded — classic PAT retirement and least privilege held). **Three GitHub App private keys** gave write access to code and releases — later used for re-entry. |
| 6 — Production deployment | Nov 19 13:40:41 | Pushed a tag matching the release pattern (`release/2026.11.19.dump-git`, author `dump-bot <dump-bot[@]localhost>`, message "Add streaming offline dump") on **their own unreviewed commit** — **misconfigured tag-protection rules** let the pipeline build & deploy without the PR-approval gate. First build failed; attacker read the failed job log and pushed a fix **30 seconds later**. Within 21 minutes: 5 pushes, 3 successful production deployments. |
| 7 — Staging & exfiltration | Nov 19 13:46:50 | The malicious code ran *inside* the production service with *its own* cloud role: `SELECT *` on the `users` and `file_references` tables → chunked files written to the customer file-attachments bucket under fake account IDs → an existing route (`GET /api/v2/template/default/{uuid}`) hijacked to serve **24-hour TTL CDN links signed with the service's own CDN key**. The attacker never touched the database or bucket directly — everything came through the CDN (`f.1passwordusercontent.com`). |
| 8 — Rollback & re-releases | Nov 19 14:11 | Rolled back 24 minutes after go-live (4 of those minutes were CDN propagation); continuous delivery suspended. Attacker retried via Repository 1 (workflow ran but CD suspended), Repository 2 (workflow to re-tag a prior malicious release), Repository 3 (injected the malicious service release into **Kubernetes manifests** to cross namespace boundaries — rejected by per-namespace isolation), and tried to unsuspend a GitHub App **11 times in under 2 minutes** using the Stage-4 App keys. |
| 9 — Credential replay | Nov 20–26 | Probing removed dump routes incl. double-encoded variants (`/off%256cine`), polling dead routes with repeated user agents (`offline-mail-monitor/1.0`, `offline-dump-downloader`), replaying revoked credentials. Last activity Nov 26. |

### Threat profile: AI-assisted operator

1Password assesses the attack as likely AI-assisted: per-task descriptive user agents consistent with AI generation, **seconds-level** credential reuse and failure-fixing, hyper-specific verbose commit messages ("Persist dump chunks every fifty thousand rows"), and re-use of dead routes from a **single IP** — unlike sophisticated operators who rotate. Late sign-in attempts used user agents `OpenCode/1.0.0` / `OpenCode-User/1.0`, associated with the **OpenCode AI coding agent** (a legitimate tool the attacker appears to have driven with).

MITRE ATT&CK highlights: T1588.007 (Obtain Capabilities: AI), T1078.004 (Valid Accounts: Cloud Accounts), T1528 (Steal Application Access Token), T1677 (Poisoned Pipeline Execution), T1074.002 (Remote Data Staging), T1567 (Exfiltration Over Web Service), T1036 (Masquerading).

## What was exposed

Account records for a subset of users in the **US environment only** (1Password.com; `.ca`/`.eu` run on separate infrastructure):

- `users` table (partial rows): names, email addresses (plus an irreversible normalized hash), account/user identifiers, timestamps, permission/preference bitmaps, **public keys** (public by design), **SRP verifier + salt + algorithm/iterations**, `verification_token` from invitation/recovery links.
- `file_references` table: item↔file association metadata (internal IDs only — **no file names or contents**).

The attacker also **copied private-repository source code and reached the CI/CD system**. All potentially exposed credentials were rotated or revoked; Crowdstrike validated the investigation and found no contradictory evidence.

## What was not exposed — and why (the crypto ceiling)

Vaults, their items, and keys; account recovery keys; the apps and browser extensions. Access logs show no vault-blob access, and architecturally it would not decrypt: the vault key is derived from the Account Password + a device-generated 128-bit **Secret Key** (guessing it: ~2 quintillion years on a 128×RTX-5090 rig, per their cited benchmark). The downloaded **SRP verifier is non-reversible and insufficient to sign in** — the server never holds password, Secret Key, or Device Key. This is the "zero-knowledge as incident insurance" property: even full read access to the users table does not cross the cryptographic boundary.

## Root-cause gaps

1. **Endpoint:** remote sessions onto corporate laptops were policy-forbidden but not technically blocked; the compromised Linux device could reach company resources **without the full security tooling stack**.
2. **Token portability:** the GitHub CLI OAuth token worked from any network once copied, with no device binding or re-auth.
3. **The tag trust gap:** the merge was the trust boundary (org-level Rulesets gate PR merges), but **deployment workflows keyed off release tags**, and tag protection was implemented per-repository (leftover variance from the mid-2026 GitLab→GitHub migration) instead of org-wide. Deployment workflows *assumed* release tags only point to reviewed code — the attacker's ruleset survey found the repo where that assumption was false.
4. **Secrets on any branch:** repository secrets were available to workflows on **any branch**, so a branch-level workflow rewrite could exfiltrate them via encoded log output — including GitHub App private keys that powered the Stage-8 re-entry.

## Existing protections that limited blast radius

- **Golden images** (minimal vendor base images pinned to exact versions).
- **Secrets via 1Password Connect** for many workflows — scoped vaults made exposure enumerable and revocation instant.
- **Per-namespace isolation** in Kubernetes with default-deny — cross-namespace manifest injection rejected.
- **Short-lived OIDC registry credentials** and **retired classic PATs** (the stolen bot PAT hit 404s everywhere).

## Remediation (breaking the chain)

- Technical control blocking inbound remote access to corporate devices; Linux devices need the full mandated tooling stack to sign in.
- Every obtained credential rotated/revoked; new detections catch **non-format secrets** (passwords, private keys) that scanner signatures miss — the first AWS key had been *detected but not rotated*.
- **Publishing credentials now issued per job by CI runners**, isolated from anything a workflow can alter, granted only to reviewed code on the default branch or tags created by approved release automation, scoped to one repository's container images.
- Tag/release protections moved from per-repository to organization-level enforcement; added detections for ruleset/environment/secret changes on critical repos.

## Incident-response pattern

Clean containment/eradication/recovery sequence: disable compromised account → revoke token → remove attacker-created access → rotate everything CI/CD could sign with → tighten GitHub/CI/CD/endpoint controls → add detections → verify no account takeover with exposed data → independent validation (Crowdstrike). The disclosure post is maintained live — a good transparency norm.

## Lessons

- **Release tags are a deployment trust boundary — enforce them org-wide.** Any write-permitted repo can create tags; if a tag triggers a deploy, an *unreviewed commit* ships. Audit every `on: push: tags:` workflow: does it verify the tag points at reviewed code, or does it trust the tag name pattern?
- **Branch-level secrets are exfiltratable via log-encoding.** GitHub masks plaintext secrets in logs, not encoded ones. Scope secrets to environment/branch, or fetch at runtime from a secrets broker (their 1Password Connect pattern shows why: scoped tokens make "what leaked?" a lookup, not an archaeology project).
- **PR-from-same-repo is trusted context.** Fork PRs withhold secrets; same-repo PRs get full workflow secrets. Ruleset gaps around branch creation turn this into a secret API.
- **A hard-coded credential found by secret scanning must be rotated, not just alerted on.** Both AWS keys the attacker used had been "detected"; least privilege is what made that survivable.
- **Zero-knowledge is incident insurance, not incident prevention.** Everything the attacker got would have been far worse if vault blobs or wrapping keys had been server-accessible. Design so "attacker can run code in our backend" still has a hard crypto ceiling.
- **AI-assisted intruders are fast, script-like, and single-IP.** Speed-of-repair (log read → fix push in 30s) and per-task user agents are now detectable signals; 1Password added detections for exactly this class.
- **Leaked recovery-link tokens are a user-side risk even when "not enough alone":** six-digit numeric codes became 10 alphanumeric chars (10⁶ → ~3.6×10¹⁵ guess space). Any "token + short code" email flow should compute its guess space.
- **Expect the phishing wave:** personalized "invitation/recovery" emails using the leaked names and addresses are the downstream harm vector; disclosures should say so and restate the never-ask-for-your-Secret-Key rule.

## See also

- `explanation-redis-github-actions-ci-compromise-dec-2026.md` — same attack class (GitHub token → CI/CD intrusion) hitting OSS infrastructure.
- `explanation-litellm-1-107-0-pypi-compromise-cook-stealer.md` — compromise landing in the build/release path rather than the data store.
- `explanation-microsoft-agent-framework-pypi-compromise.md` — CI/CD-adjacent credential theft in OSS release pipelines.

## References

- [Technical analysis of the November 2026 security incident — 1Password blog, 2026-12-17](https://1password.com/blog/security-incident-technical-analysis-nov-2026)
- [Update on a security incident involving 1Password's backend systems — 1Password blog, 2026-11-25](https://1password.com/blog/update-on-nov-2026-security-incident)
- [1Password Security Whitepaper (design docs since 2015)](https://agilebits.github.io/security-design/)
- [How we use SRP — 1Password engineering](https://1password.com/blog/developers-how-we-use-srp-and-you-can-too)
- [MITRE ATT&CK T1677 Poisoned Pipeline Execution](https://attack.mitre.org/techniques/T1677/)

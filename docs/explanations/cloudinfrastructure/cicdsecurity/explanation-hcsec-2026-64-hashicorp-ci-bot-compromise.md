---
title: 'HCSEC-2026-64: HashiCorp CI Bot Compromise and Why a Valid Signature Stops
  Being Proof'
diataxis: Explanation
domain: cloud-infrastructure
topic: ci-cd-security
source: HackerNews
source_url: https://discuss.hashicorp.com/t/hcsec-2026-64-security-update-regarding-hashicorp-ci-systems/78844
date: 2026-12-08
keywords:
- knowledge-base
- ci-cd-security
- cloud-infrastructure
- explanations
---
# HCSEC-2026-64: HashiCorp CI Bot Compromise and Why a Valid Signature Stops Being Proof

## What happened

On **5 December 2026** (a Saturday), two long-lived HashiCorp **bot accounts** — `hc-github-team-secure-vault-core` (created 2021; normally syncs commits to `hashicorp/vault` main and publishes Vault plugin releases) and `hashibot-web` (created 2020; docs content sync) — pushed secret-stealing branches to **12 `hashicorp` repositories**, including Vault, Consul, Packer, dev-portal, and the AWS/Google/Azure/HCP Terraform providers. HashiCorp confirmed the incident in **HCSEC-2026-64** (published 7 Dec 18:51 UTC): credentials used in build, signing, and distribution were potentially accessed; no evidence yet that published releases were compromised; new releases are restricted while credential rotation continues.

Per Aikido's analysis, credentials **left the CI environment** of at least six repos. Exposed material appears to include:

- `HC_RELEASES_KEY_PROD` / `HC_RELEASES_KEY_STAGING` and **Signore** (HashiCorp's signing service) client credentials — i.e. the ability to build, sign and publish a release.
- Artifactory tokens (publish build artifacts), a **Terraform Registry sync token** (feed provider releases to the Registry), several GitHub tokens including an `ELEVATED_GITHUB_TOKEN`, and a **Vercel API token for developer.hashicorp.com** — the site hosting install commands and download links for every HashiCorp product.

**The real risk is the next release, not the current ones.** Existing lock-file checksums still protect versions you already use; a *future* tampered release would carry a valid signature because the signing keys themselves are suspect.

## Attacker tradecraft (StepSecurity reconstruction)

From public GitHub metadata, 25 attacker files across 29 commits and 80+ workflow runs show an attacker who **changed exfiltration technique six times in ~80 minutes** after payloads were held:

1. `toJSON(secrets)` + GitHub OIDC token minting (AWS/Azure/GCP) + outbound POST → **held** by approval gates in three repos.
2. Switched to **named secrets** + outbound POST → ran.
3. Named secrets + artifact upload, **no network at all** → ran.
4. Exfil inside a Go test `init()` or an existing composite action, executed by the repo's own `pull_request` jobs → ran.
5. Exfil printed to logs **base64/hex-encoded** — GitHub masks secret *values* but not encoded copies; the azurerm test printed an Azure service-principal certificate + password base64, packer printed AWS keys hex.
6. After a second hold, used an innocuous **"echo hello" canary** to confirm workflows ran again, then resumed network exfil — including through **Vercel preview builds** (`next.config.ts`), outside GitHub entirely.

Notable details: the attacker referenced a branch in the *private* `hashicorp/vault-enterprise` repo as a reusable workflow with `secrets: inherit` (insider-level CI knowledge), picked secret names from HashiCorp's own public workflow files down to date-stamped ones, and left a commit email matching no default-branch commit on GitHub — a cheap anomaly-detection tripwire that was missed.

## Defenses that worked, and their limits

| Control | Outcome |
|---|---|
| Heuristic holds (`toJSON(secrets)` + OIDC blocked) | Slowed attacker ~90 s; defeated by canary + variant payloads |
| "Workflow Security Audit" check failing on PRs | Did not stop sibling jobs (Provider Tests completed 3×) |
| Lock-file checksums (`.terraform.lock.hcl`) | **Still protect pinned versions** — the strongest remaining control |
| Release signature verification | **Hollowed out** — signing credentials are among the stolen set |

## Concrete actions while rotation is incomplete

1. **Pin exact provider/Vault/Consul versions published before 5 Dec** and commit `.terraform.lock.hcl`. Last-good snapshots: terraform-provider-aws v6.75.0 (3 Dec), azurerm v5.16.0 (3 Dec), google/google-beta v8.12.0 (17 Nov), hcp v0.115.0 (22 Oct), Consul v2.1.1 (1 Dec), Vault v2.2.2 (12 Nov).
2. **Pause automated upgrades** (Dependabot/Renovate, `terraform init -upgrade`, `latest` tags) for HashiCorp software.
3. **Use only official channels** (registry.terraform.io); do not copy install commands from web pages without cross-checking — the Vercel token could alter developer.hashicorp.com.
4. Treat a release published at an odd time, by an odd account, or without matching tag/changelog/announcement as suspect — a valid signature alone is no longer sufficient.
5. If you use HashiCorp GitHub Actions by tag (`setup-terraform`, `vault-action`, …), pin to the current tag→**commit SHA**; 30 action repos show no changes since 4 Dec.
6. Hunt for the published IOCs: `154.192.25[.]245`, `32.197.127[.]15`, `84.75.40[.]249`, `euploading[.]com`, `app.lhr[.]life`.
7. **Pulumi users**: bridged providers (compiled in Pulumi's own pipelines) are unaffected; users of *Any Terraform Provider* packages or Pulumi HCL with `hashicorp/*` providers should pin exact pre-5-Dec versions (e.g. `hashicorp/aws = "6.75.0"`, not `~> 6.0`).

## Generalizable lessons for any org running CI/CD

- **Long-lived machine-user PATs replicated across workflows are single points of failure.** The Vault bot's `ELEVATED_GITHUB_TOKEN` is referenced by 17 workflow files that run on every same-repo PR — any step with `sudo` can dump the runner environment (cf. the 2025 tj-actions attack). Scope tokens per-workflow, prefer OIDC with short-lived credentials, and audit which secrets each job can see.
- **Log masking is not exfiltration prevention** — encoded copies (base64/hex) bypass GitHub's secret masking. Alert on large base64/hex blobs in logs.
- **Approval-gate whack-a-mole is containment, not prevention**, against an attacker holding a valid write token. Combine it with commit-identity anomaly alerts (unknown commit emails), branch-creation alerts from bot accounts, and alerting when a normally-active bot goes silent (Vault `main` had no commits for 87+ hours).
- **Artifact-signing trust chains must assume CI compromise**: keep signing out of the general CI environment (HSM/brokered signing, 2-person rule for releases) so a CI breach cannot mint valid signatures. This is the same lesson as the JetBrains Cadence incident — see [[howto-cicd-compromise-response-jetbrains-cadence]] for the response playbook side.

## References

- [HCSEC-2026-64 — Security Update Regarding HashiCorp CI Systems (official bulletin)](https://discuss.hashicorp.com/t/hcsec-2026-64-security-update-regarding-hashicorp-ci-systems/78844)
- [Stolen HashiCorp release keys put Terraform and Vault users at risk — Aikido Security](https://www.aikido.dev/blog/stolen-hashicorp-release-keys-users-at-risk)
- [Six Payloads in 80 Minutes: How the HashiCorp CI Attacker Adapted — StepSecurity](https://www.stepsecurity.io/blog/hashicorp-ci-bot-compromise-timeline)
- [What the HashiCorp CI incident means for Pulumi users — Pulumi blog](https://www.pulumi.com/blog/hashicorp-ci-security-incident-pulumi/)

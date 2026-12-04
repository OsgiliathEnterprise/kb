---
title: How to Keep GitHub Actions Working Now That Hosted Runners Can Land on AWS
diataxis: How-to Guide
domain: developer-tools-practices
topic: ci-performance
source: DEV.to Tech News
source_url: https://dev.to/mango7777/how-to-keep-github-actions-working-now-that-hosted-runners-can-land-on-aws-3j7i
date: 2026-12-04
keywords:
- knowledge-base
- ci-performance
- developer-tools-practices
- how-to
---
# How to Keep GitHub Actions Working Now That Hosted Runners Can Land on AWS

## Goal
Keep CI pipelines that depend on Azure-specific network trust working after GitHub moved eligible hosted Linux runners onto a **multi-cloud compute pool** (AWS + Azure). A workflow that passed on Monday and fails on Tuesday, with no YAML change, is the signature symptom.

## What changed (and what didn't)
- On **October 28, 2026**, GitHub announced that eligible jobs on GitHub-hosted Linux runners may now run on **AWS as well as Azure**, to add capacity, cut queue times, and improve resilience at peak demand.
- Scope: standard **2-core and 4-core** Linux runners and compatible larger runners *without* specialised configuration. **Not covered**: Windows runners (macOS runners live in GitHub's own macOS cloud), private networking, other specialised setups.
- **Free / Pro / Team**: eligible runners join the pool automatically — no opt-in, already in the rollout.
- **Enterprise Cloud**: you opt in via *Enterprise Settings → Policies → Actions → General → Hosted compute cloud providers* (enable AWS compute). If you do nothing, your enterprise stays on the existing pool.
- It's a **rolling change**: you cannot choose the cloud per job, so failures appear only *some of the time*. A rerun landing on Azure again proves nothing about whether a fix worked — don't close the ticket after one green run.

## Step 1: Find what trusts Azure
Hunt for anything that decides whether to trust your CI by its **source address**:
- Database or Redis firewalls listing Azure datacenter ranges for CI access
- Storage account network rules and key vault firewalls
- Microsoft Entra Conditional Access policies that only trust Microsoft-owned networks
- Third-party services where a vendor was given a CIDR list years ago

Search your infrastructure-as-code (Terraform/Bicep) first — hard-coded ranges are usually there:

```bash
grep -rnE '([0-9]{1,3}\.){3}[0-9]{1,3}/[0-9]{1,2}' infra/
```

## Step 2: Pull the real list from the meta API
GitHub publishes **all** runner IP ranges, including the new AWS ones, in the `actions` array of the meta endpoint. Keep allowlists synced with *that* endpoint, not with a cloud provider's published ranges:

```bash
curl -s https://api.github.com/meta | jq -r '.actions[]' > actions-ranges.txt
wc -l actions-ranges.txt
```

An independent write-up (Metarix) counted **7,081 ranges** in that array on Oct 29 — **1,528 of them IPv6**. Verified live on 2026-12-04 against `GET https://api.github.com/meta`: the `actions` array then held **8,350 ranges (2,728 IPv6 / 5,622 IPv4)** — up ~18% in about five weeks, which is exactly why this needs a scheduled sync, not a one-off copy-paste. The list is updated roughly **once a week**, so treat this as a scheduled sync (e.g. a weekly job that opens a PR for human approval), not a one-off copy-paste.

To diagnose a specific failure, print the runner's public address from a throwaway step (curl an IP-echo service) and check membership:

```bash
python3 -c "import ipaddress,sys; ip=ipaddress.ip_address(sys.argv[1]); print(any(ip in ipaddress.ip_network(l.strip()) for l in open('actions-ranges.txt')))" 203.0.113.7
```

`True` means the address is inside GitHub's published runner ranges — a firewall that rejected it simply doesn't list them. Faster than reading firewall logs.

**Important caveat**: because there are so many ranges, GitHub's docs **do not recommend** using them as allowlists for internal resources. For anything that needs a fixed address, use a **larger runner with a static IP range** or a **self-hosted runner**. If CI is the only reason a private database accepts connections, moving that job off hosted runners is the better answer. Short-lived credentials such as OIDC federation are a better trust signal than a network address.

## Step 3: Check Azure credential code
Both AWS EC2 and Azure expose instance metadata at `169.254.169.254`. Some Azure Identity SDKs treat an EC2 response from that address as a failed managed-identity sign-in and **stop trying other credentials** before reaching the Azure CLI session that `azure/login` created — so the job fails even though login succeeded:

```
DefaultAzureCredential: failed to acquire a token. ManagedIdentityCredential authentication failed.
GET http://169.254.169.254/metadata/identity/oauth2/token
RESPONSE 401: 401 Unauthorized
```

Fix for Go apps on `azidentity` ≥ 1.11.0 — pin the credential explicitly in the step that runs the app:

```yaml
- name: Run application
  env:
    AZURE_TOKEN_CREDENTIALS: AzureCLICredential
  run: ./application
```

Other languages and SDK versions vary in how you narrow `DefaultAzureCredential`; alternatives are constructing `AzureCLICredential` directly or fully configuring workload identity / environment credentials. (This detail comes from Metarix's reading of GitHub's troubleshooting guidance — verify against your own SDK before relying on it.)

## Step 4: Get the Enterprise Cloud order right
If you administer an enterprise, **don't flip the policy first**. Do Steps 1–3 *before* enabling AWS compute under Hosted compute cloud providers — the switch is what sends jobs to the new ranges. On Free/Pro/Team there's no switch to wait for; those accounts are already in the rollout, so the audit work is urgent for them.

## A plan that fits in a week
1. **Inventory** hard-coded address ranges in IaC (grep above).
2. **Locate** where failing jobs actually run (IP-echo step + membership check above).
3. **Schedule the sync**: weekly job downloads the `actions` array and updates the allowlist in code via PR — matches GitHub's ~weekly publish cadence; run against staging first (a 7,000-line rule change deserves a second pair of eyes).
4. **List pipelines that truly need a stable address** → candidates for larger runners with static IP ranges or self-hosted runners.

## Troubleshooting
| Symptom | Likely cause / fix |
| --- | --- |
| Job fails only some of the time | Rolling multi-cloud rollout; audit allowlists (Steps 1–2) |
| Entra sign-in from CI blocked | Check sign-in logs for the source address; if outside your Conditional Access trust ranges, sync the policy with the `actions` array — don't loosen it |
| Azure SDK 401 from `169.254.169.254` | EC2 metadata collision; pin `AzureCLICredential` (Step 3). The login step may have passed, which makes this confusing |
| Job needs a fixed address | Larger runner with static IP range, or self-hosted runner (GitHub's own recommendation) |

## References
- [How to Keep GitHub Actions Working Now That Hosted Runners Can Land on AWS (DEV.to, Mango Developer)](https://dev.to/mango7777/how-to-keep-github-actions-working-now-that-hosted-runners-can-land-on-aws-3j7i)
- [GitHub Changelog: GitHub Actions adds multi-cloud compute to improve reliability (2026-10-28)](https://github.blog/changelog/2026-10-28-github-actions-adds-multi-cloud-compute-to-improve-reliability) — confirms eligible Linux hosted runner jobs may now run on AWS in addition to Azure; Free/Pro/Team join automatically, Enterprise Cloud opts in via Settings→Policies→Actions→General (path corrected by editor's note 2026-11-02)
- [GitHub REST API: Get GitHub meta (api.github.com/meta)](https://docs.github.com/en/rest/meta) — source of the `actions` IP-range array

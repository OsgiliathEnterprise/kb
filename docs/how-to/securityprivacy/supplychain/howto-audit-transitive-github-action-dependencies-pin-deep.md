---
title: How to Audit Transitive GitHub Action Dependencies with pin-deep
diataxis: How-to Guide
domain: security-privacy
topic: supply-chain
source: DEV.to Tech News
source_url: https://dev.to/haoli/pin-deep-you-pinned-your-actions-but-your-actions-didnt-pin-theirs-3830
date: 2026-10-12
keywords:
- knowledge-base
- supply-chain
- security-privacy
- how-to
---
# How to Audit Transitive GitHub Action Dependencies with pin-deep

## The depth problem nobody checks

The standard advice is: pin every GitHub Actions `uses:` to a **full commit SHA** so a compromised tag can't rug-pull your CI. That protects *your* workflow file — but not what those pinned actions themselves depend on.

The **tj-actions incident (CVE-2025-30066)** is the textbook case: `tj-actions/changed-files` (used by **23,000+ repositories**) was compromised in March 2025 with a payload that leaked CI/CD secrets into workflow logs — attackers had retroactively moved its version tags to point at a malicious commit. The initial vector was itself one level deeper: a compromise of **`reviewdog/action-setup@v1` (CVE-2025-30154)** around the same time, which the tj-actions workflow depended on. Pinning `changed-files` itself wasn't enough — the hole was inside **the dependency of a pinned dependency** (see the CISA alert, updated 2025-03-19).

> "You pinned your Actions, but the Actions you pinned didn't pin their dependencies."

`pin-deep` checks exactly that: give it a workflow file or a single pinned `uses:` value, and it **recursively fetches the `action.yml` of every SHA-pinned action** — up to a configurable depth, with cycle protection — and flags every nested `uses:` that isn't pinned to a full commit SHA.

## How to use it

```bash
pip install pin-deep
pin-deep .github/workflows/ci.yml
```

Example output — note the full **chain** that produced the hole:

```
[unpinned] depth=2 actions/cache@v3
    source: action.yml of actions/setup-python@aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
    chain:  acme/root@aaa...  ->  actions/setup-python@aaa...  ->  actions/cache@v3
    note:   not pinned to a full commit SHA
```

## Design decisions that matter

- **Only full SHAs get recursed into.** A floating tag has no fixed content to analyze — auditing its children would audit *today's* state, not the state you ship. Unpinned refs are flagged, never followed.
- **Short SHAs are warnings, not passes.** Seven hex chars technically resolve, but they're weaker than a full 40/64-char SHA. `--strict` fails CI on short SHAs too.
- **Depth defaults to 3** — deep enough to catch the reviewdog-shaped hole, shallow enough to finish quickly.
- **Exit code 1 on findings**, so it drops straight into CI. `GITHUB_TOKEN` is used for the API fallback; public repos need nothing.
- Standard library only, no dependencies.

## Why not just a workflow linter?

Static linters like **zizmor** analyze *your* `uses:` lines. `pin-deep` checks one level further: what your *pinned* actions themselves depend on, recursively. Pinning has a **depth dimension** that flat linting doesn't model — and when it finds a hole it tells you the exact chain of actions that put it there.

![Diagram 1 — howto-audit-transitive-github-action-dependencies-pin-deep](howto-audit-transitive-github-action-dependencies-pin-deep-excalidraw-1.svg)

## The official answer: GitHub Actions workflow lockfiles (GA, 2026-10-28)

The depth problem that `pin-deep` targets went mainstream: GitHub shipped **workflow dependency lockfiles**, public preview 2026-10-14 and **generally available 2026-10-28** (Universe '26). Key facts:

- A machine-generated `.github/workflows/actions.lock` (created by the `gh actions-lock` CLI extension from the [github/gh-actions-lock](https://github.com/github/gh-actions-lock) repo; never edited by hand) pins a full commit SHA to **every action your workflows depend on, including transitive dependencies** — the same recursion `pin-deep` audits for.
- Per dependency the lockfile records `ref`, `commit`, and the source repo's numeric `owner_id`/`repo_id`, so GitHub Actions verifies at run time that the repo behind the name is still the one you locked; commits only reachable in a fork are rejected.
- For onboarded workflows, **in-file SHA pinning is no longer necessary** — the lockfile is the stronger mechanism, and it satisfies the org policy "Require actions to be pinned to a full-length commit SHA". A new **"Require lockfile"** policy lets enterprise/org/repo admins mandate lockfiles. Dependabot regenerates the matching lock entry in the same PR when it bumps an action.
- **Gaps that still need manual pinning:** lockfiles do *not* cover reusable-workflow calls (`jobs.<job_id>.uses` — pin those to a full SHA yourself), and a reusable workflow's own dependencies are covered by the lockfile of the repo where it's *defined*, not the caller's. Locking also doesn't make a dependency *safe* — review before locking.

**Where `pin-deep` still fits:** it's a zero-dependency auditor that works on any host (not just GitHub), needs no onboarding, reports the exact *chain* of unpinned nested `uses:` in your pinned actions, and works before/without adopting the official lockfile. Complementary today: use the official lockfile for enforcement + Dependabot updates on GitHub, and `pin-deep` (or `--strict`) as a quick audit of what the pinned actions themselves do — which is precisely the tj-actions/reviewdog lesson.

Related Actions supply-chain hardening since the original note: GitHub began **blocking `pull_request_target` by default in affected public repos, enforcement from 2026-12-02**.

## References

- [pin-deep: you pinned your Actions, but your Actions didn't pin theirs (DEV.to)](https://dev.to/haoli/pin-deep-you-pinned-your-actions-but-your-actions-didnt-pin-theirs-3830)
- [pin-deep on GitHub](https://github.com/hahahahahahahahah6/pin-deep)
- [pin-deep on PyPI](https://pypi.org/project/pin-deep/)
- [GitHub: pinning actions to commit SHAs](https://github.com/orgs/community/discussions/25756)
- [CISA alert: supply-chain compromise of tj-actions/changed-files (CVE-2025-30066) and reviewdog/action-setup (CVE-2025-30154), updated 2025-03-19](https://www.cisa.gov/news-events/alerts/2025-03-18/supply-chain-compromise-third-party-tj-actionschanged-files-cve-2025-30066-and-reviewdogaction)
- [GHSA-mrrh-fwg8-r2c3 — tj-actions/changed-files through 45.0.7](https://github.com/advisories/ghsa-mrrh-fwg8-r2c3)
- [Wiz: tj-actions/changed-files supply chain attack](https://www.wiz.io/blog/github-action-tj-actions-changed-files-supply-chain-attack-cve-2025-30066)
- [Mini Shai-Hulud — the TanStack npm worm (related KB note)](../../../explanations/securityprivacy/supplychain/explanation-tanstack-mini-shai-hulud-npm-worm-supply-chain-attack.md)
- [GitHub Docs: Workflow dependency lockfiles](https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles)
- [GitHub Changelog: Workflow lockfiles in public preview (2026-10-14)](https://blog.github.com/changelog/2026-10-14-github-actions-workflow-lockfiles-in-public-preview/)
- [GitHub Changelog: Workflow lockfiles generally available (2026-10-28)](https://blog.github.com/changelog/2026-10-28-github-actions-workflow-lockfiles-are-generally-available/)
- [github/gh-actions-lock (CLI extension)](https://github.com/github/gh-actions-lock)
- [GitHub Docs: Locking action dependencies in a repository's workflows](https://docs.github.com/en/actions/how-tos/secure-your-work/lock-workflow-dependencies)

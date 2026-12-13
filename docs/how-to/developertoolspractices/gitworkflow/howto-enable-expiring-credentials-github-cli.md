---
title: How to Enable Expiring, Auto-Refreshing Credentials in GitHub CLI (and What
  Will Break)
diataxis: How-to Guide
domain: developer-tools-practices
topic: git-workflow
source: DEV.to Tech News
source_url: https://dev.to/mango7777/github-cli-now-offers-expiring-tokens-enable-them-carefully-some-scripts-will-break-28i8
date: 2026-12-01
keywords:
- knowledge-base
- git-workflow
- developer-tools-practices
- how-to
---
# How to Enable Expiring, Auto-Refreshing Credentials in GitHub CLI (and What Will Break)

## Goal
Stop creating long-lived personal access tokens on developer laptops. GitHub shipped a public preview (announced 2026-10-21, [GitHub CLI v2.103.0](https://github.com/cli/cli/releases)) of expiring, automatically refreshing OAuth credentials: `gh` stores a short-lived access token alongside a rotating refresh token and refreshes it in the background. A leaked access token becomes unusable within hours instead of staying valid indefinitely — which turns most real-world leak scenarios (screenshot, committed `.env`, pasted terminal log, compromised dev machine) from "rotate everything" into "wait for it to lapse".

## Prerequisites
- GitHub CLI **v2.103.0 or newer** (`gh --version`).
- Server support: github.com and ghe.com today; **GitHub Enterprise Server 3.23+**. On servers without support, `--expiring` falls back silently to a normal non-expiring token — the flag requests refreshable credentials, it never hard-fails.
- For git-over-HTTPS use: **git 2.46 or newer** (lets `gh` mark expiring credentials so git doesn't cache them past their lifetime; older git still works but prints a one-time upgrade recommendation). Check with `git --version`.

## Steps

### 1. Opt in
Two ways, both opt-in and backward compatible (existing sign-ins and manually supplied tokens keep working as before):

```bash
# Per login:
gh auth login --expiring

# Or for every future sign-in:
gh config set expiring_credentials enabled
```

Day-to-day there is nothing new to run — `gh` refreshes the credential in the background. Inspect state (including when the current access token expires) with:

```bash
gh auth status
```

### 2. Wire git through gh as credential helper
If git itself does the pushing/pulling over HTTPS, GitHub strongly recommends:

```bash
gh auth setup-git
```

This lets `gh` serve and refresh the credential for git, so an expiring token is handled correctly instead of being cached by git's credential store.

### 3. Audit what will break (read this twice)
Expiring access tokens are short-lived, so **anything that captures a token once and reuses it later will eventually hold an expired token**:

- Scripts and extensions that run `gh auth token` and store the result.
- Anything that copies the token into another tool (editor extensions, Docker build scripts, local helper scripts).

The fix: read the token **fresh each time** with `gh auth token` — it refreshes when needed rather than returning a cached value. If a workflow genuinely depends on a long-lived token, hold off opting in for that workflow.

Practical team rollout plan:
1. Search repositories, dotfiles and onboarding scripts for `gh auth token`; anything that stores the output or exports it to an env var once per day needs rethinking.
2. Check which tools take a token from `gh` (editor extensions, build scripts, local helpers are the usual suspects).
3. Pilot with a small group of developers on laptops, where interactive use is the norm.
4. Leave long-running unattended automation alone for now — an expired token is hardest to notice there.

## Notes and Context
- GitHub plans to make expiring credentials the **default for new sign-ins** in a future release — audit your scripts before that lands, not after.
- This complements existing credential hygiene: it addresses the developer-laptop case specifically; CI should still prefer short-lived OIDC or environment-scoped tokens rather than any personal token.

## References
- [GitHub CLI Now Offers Expiring Tokens. Enable Them Carefully, Some Scripts Will Break (DEV.to)](https://dev.to/mango7777/github-cli-now-offers-expiring-tokens-enable-them-carefully-some-scripts-will-break-28i8)
- [GitHub Changelog: GitHub CLI — Opt in to expiring, auto-refreshing OAuth tokens](https://github.blog/changelog/2026-10-21-github-cli-opt-in-to-expiring-auto-refreshing-oauth-tokens/)
- [gh auth login manual (cli.github.com)](https://cli.github.com/manual/gh_auth_login)

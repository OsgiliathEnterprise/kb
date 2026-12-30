---
title: 1Password CLI authorization is account-scoped, not resource-scoped
diataxis: Explanation
domain: identity-security
topic: secrets-management
source: HackerNews
source_url: https://www.1password.community/developers-76/cli-authorization-should-grant-only-the-requested-environment-vault-or-item-not-the-whole-account-26621
date: '2026-12-30'
keywords:
- knowledge-base
- secrets-management
- identity-security
- explanations
---
# 1Password CLI authorization is account-scoped, not resource-scoped

The RSS item is a community feature request, not an announcement of a new authorization feature. Its security concern is consistent with 1Password's official app-integration documentation: authorization is per account, while the commands shown in the request name a narrower environment, vault, item, or field.

![Current account authorization versus requested resource scope](explanation-1password-cli-authorization-scope.svg)

## Current documented model

The official documentation states that:

- each new terminal window or tab requires authorization;
- authorization is limited to one account at a time;
- the session expires after 10 minutes of inactivity and has a hard limit of 12 hours;
- on macOS and Linux, authorization extends to sub-shell processes in that terminal window;
- on Windows, sub-shell commands require separate authorization;
- locking the app revokes prior authorization, although an already running process may finish its task.

The session credential identifies the terminal window or application. The CLI communicates with the desktop app through an inter-process channel, and the app verifies the CLI's identity before accepting messages.

## Why the requested commands expose a scope gap

The community post gives these examples:

```bash
op run --environment <environment-id> -- printenv
op item get <item> --vault <vault>
op read "op://<vault>/<item>/<field>"
```

The poster reports that the desktop prompt authorizes the whole account even when the command names one resource. On macOS/Linux, that means another process in the same terminal session, including an install script or AI coding agent, may be able to invoke the CLI against other accessible vaults in the authorized account.

The requested design would limit approval to:

- only the named environment for `op run --environment`;
- only referenced items or fields for `op run` and `op inject`;
- only the requested item or field for `op item get` and `op read`;
- only the named vault when `--vault` is present.

This is a requested behavior. Do not assume per-item or per-environment CLI authorization is already available.

## Practical risk controls with the current model

1. Use a dedicated terminal for secret access and avoid running untrusted install scripts or agents in that session.
2. Remember that sub-shells can inherit the authorization on macOS/Linux; opening a new terminal creates a new authorization boundary.
3. Lock the 1Password app when revocation is needed, while accounting for the documented allowance for an already running process to finish.
4. Evaluate service accounts for automation only with an explicit token-storage and vault-scope policy; the community post notes that service accounts have long-lived-token and vault-access limitations.

## Verification and limits

- The official 1Password app-integration security page was retrieved and confirms the account, session, expiry, and sub-shell behavior.
- The community post's requested per-resource behavior was not verified as implemented.
- The three supplementary web searches returned no results.
- Related background: [[explanation-secrets-access-methods-tradeoffs]].

## References

- [1Password Community: CLI authorization should be limited to the requested resource](https://www.1password.community/developers-76/cli-authorization-should-grant-only-the-requested-environment-vault-or-item-not-the-whole-account-26621)
- [1Password documentation: app integration security](https://developer.1password.com/docs/cli/app-integration-security/)

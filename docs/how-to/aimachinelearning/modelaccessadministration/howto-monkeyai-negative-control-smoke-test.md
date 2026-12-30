---
title: Run a Negative-Control Smoke Test for a New MonkeyAI Team Model Grant
diataxis: How-to Guide
domain: ai-machine-learning
topic: model-access-administration
source: DEV.to Tech News
source_url: https://dev.to/jiwootanaka993/a-negative-control-smoke-test-for-a-new-team-model-grant-27jp
date: 2026-12-29
keywords:
- knowledge-base
- model-access-administration
- ai-machine-learning
- how-to
---
# Run a Negative-Control Smoke Test for a New MonkeyAI Team Model Grant

A successful login by the directly granted user is not enough to validate a new team-model grant. Test a direct user, a group-only user, and an outsider, and compare the result with a separately stated record-based expectation.

## 1. Capture the source records

Record the signed-in account, current group memberships, the model's `enabled` flag, and the editor's grant lists. In the cited editor mapping:

```text
authorization.group_ids -> groupIds
authorization.user_ids  -> memberIds
enabled                -> enabled (separate boolean)
```

Missing list fields are displayed as `[]`; an empty displayed list does not distinguish an omitted source key from an explicitly empty key.

## 2. Define a hypothetical expectation before testing

For illustration only, define:

```text
candidate_access(u) = enabled AND (u in memberIds OR u belongs to a group in groupIds)
```

This is bookkeeping, not a claim about MonkeyAI server enforcement.

## 3. Use three accounts

Given a hypothetical model `Atlas`, `groupIds = ["design"]`, `memberIds = ["u-22"]`, and memberships `design = {u-22, u-31}`, `research = {u-47}`:

| Account | Record calculation | Hypothetical client result | Interpretation |
| --- | --- | --- | --- |
| `u-22` | Direct and group path | Sees Atlas | Consistent positive control |
| `u-31` | Group-only path | Does not see Atlas | Mismatch: unresolved, not proof of denial |
| `u-47` | No direct or targeted-group path | Does not see Atlas | Consistent negative control |

The direct-user test alone would miss the group-path case. If `u-31` moves from `design` to `research`, recalculate the expectation before changing grants; the same client observation now agrees with the records.

## 4. Treat mismatches as investigation triggers

Do not blindly append the user to `memberIds`. First confirm the signed-in identity, current membership, enablement, and grant records. If the deployment exposes a server-side access result, collect it; otherwise escalate with the snapshot and client observation. A second screenshot of the same editor cannot settle a server/client disagreement.

## Limits

The article's accounts and observations are hypothetical and were not executed. Three consistent accounts do not prove access for every member, and the editor mapping does not describe all server-side authorization paths.

## References

- [Original negative-control smoke-test article](https://dev.to/jiwootanaka993/a-negative-control-smoke-test-for-a-new-team-model-grant-27jp)
- [MonkeyAI model editor mapping at the cited revision](https://github.com/chaitin/MonkeyAI/blob/1c519dd74bd790bde9ce1c561c6760c425aea3ce/monkeyai/web/src/pages/admin/models-page.tsx#L319-L325)
- [Related KB: member and grant triage](howto-triage-monkeyai-member-model-grant.md)

---
title: Triage MonkeyAI 'Member Exists but Team Model Is Missing' by Checking Both
  Records
diataxis: How-to Guide
domain: ai-machine-learning
topic: model-access-administration
source: DEV.to Tech News
source_url: https://dev.to/meeraiyer713/member-exists-but-the-team-model-is-missing-a-triage-table-4kom
date: 2026-12-29
keywords:
- knowledge-base
- model-access-administration
- ai-machine-learning
- how-to
---
# Triage MonkeyAI 'Member Exists but Team Model Is Missing' by Checking Both Records

A missing team model should not be fixed by immediately adding the requester to a grant list. In the cited MonkeyAI self-host flow, member creation and model granting are separate administrative steps:

- add or inspect a member under **System → Members / Groups**;
- inspect or grant a team model under **Resources → Models**;
- check both the model's `enabled` state and whether the member or one of their groups is a grant target.

The model editor displays stored editor state, not the server's final access-control decision. A screenshot therefore cannot prove what the signed-in client will do.

![Member, group, and model grant records used for access triage](monkeyai-model-access-triage.svg)

## Triage procedure

1. Identify the exact account that signed in.
2. Read the member record and every listed group membership.
3. Read the model's `enabled` flag and every direct or group grant target.
4. Apply this record-level rule only as a hypothesis:
   - member absent: resolve member setup first;
   - model disabled: resolve enablement before grant interpretation;
   - member present and enabled, but no direct or group path: classify as a missing grant path;
   - member present and enabled, with a direct or group path: do not add another grant on this evidence; inspect the signed-in client and server-side behavior if the model remains missing.
5. If checks pass but the client still lacks the model, collect the account identity, client observation, and available server-side authorization diagnostics.

## Worked example — hypothetical, not observed

Suppose `Team-Reader` is enabled and only the group `Analysts` is a grant target. Ben belongs to `Analysts`; Asha does not; Cora has no member record. Under the rule above:

| Requester | Record-level result | Next action |
| --- | --- | --- |
| Asha | No direct or group path | Add Asha to `Analysts` or grant directly, if that matches intent |
| Ben | Path through `Analysts` | Do not add a duplicate individual grant; test the client |
| Cora | No member record | Confirm/create the member before editing grants |

If Ben is later removed from `Analysts` while the model record stays unchanged, the record-level result changes to missing grant path. That demonstrates why membership must be collected at test time.

## Limits

The article's names and observations are invented illustrations. The cited material does not establish group nesting, propagation delay, client caching, quota/entitlement accounting, or server enforcement. Verify the current MonkeyAI revision and actual deployment before applying the procedure.

## References

- [Original triage-table article](https://dev.to/meeraiyer713/member-exists-but-the-team-model-is-missing-a-triage-table-4kom)
- [MonkeyAI self-host setup guide at the cited revision](https://github.com/chaitin/MonkeyAI/blob/1c519dd74bd790bde9ce1c561c6760c425aea3ce/README.md#self-host-monkeyai)
- [Model editor source at the cited revision](https://github.com/chaitin/MonkeyAI/blob/1c519dd74bd790bde9ce1c561c6760c425aea3ce/monkeyai/web/src/pages/admin/models-page.tsx#L319-L325)

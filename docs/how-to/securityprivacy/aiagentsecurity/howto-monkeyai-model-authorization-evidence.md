---
title: Verify MonkeyAI Model Access Without Treating Billing Grants as Authorization
diataxis: How-to Guide
domain: security-privacy
topic: ai-agent-security
source: DEV.to Tech News
source_url: https://dev.to/jiwoowu364/monkeyai-a-billing-grant-row-is-not-model-authorization-odk
date: '2026-12-25'
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- how-to
---
# Verify MonkeyAI Model Access Without Treating Billing Grants as Authorization

A billing row named `grant` and a model editor entry are different kinds of evidence. The source article is AI-assisted and labels its ticket examples hypothetical; the procedure below separates product facts from the proposed audit rule.

## Product facts to check

The MonkeyAI README describes this self-hosted setup sequence:

1. In **System → Members / Groups**, add the member or group.
2. In **Resources → Models**, grant that member or group access to the team model.
3. In the client, sign in and select the model in a conversation. If it is missing, check the model's enabled state and the member's or group's accessibility.

The cited billing source defines separate filter lists:

```text
CATEGORY_FILTERS = ["model", "tool", "environment", "other"]
ENTRY_FILTERS = ["charge", "grant", "reset", "refund", "adjustment"]
```

Thus `grant` is a billing entry type. It is not, by itself, a model authorization record. The cited model editor also models `enabled` and `authorization.user_ids` / `authorization.group_ids`; the article describes the UI mapping to `groupIds` and `memberIds`. Editor state is not proof of the server's access-control decision.

## Audit procedure

1. **Create the intended scope.** Add the member or group and grant the intended model under **Resources → Models**.
2. **Record the editor snapshot.** Save `enabled`, `authorization.user_ids`, and `authorization.group_ids` as evidence of the requested configuration. Do not infer a backend decision from this snapshot.
3. **Observe the member's actual path.** Have the member sign in to the client and select the model in a conversation. If the model is absent, check enabled state and accessibility as the README directs.
4. **Classify billing evidence separately.** A billing view filtered by `grant` and `model` can explain usage or billing entries, but it cannot satisfy the access check.
5. **Escalate when server enforcement is required.** If the audit needs proof of server-side authorization rather than a successful client selection, inspect the decision record or API exposed by the deployed MonkeyAI version. The cited source does not establish that such a record exists.

### Hypothetical ticket from the article

Ticket **T-88** is invented: member `u-104` needs model `m-7`.

| Evidence | What it proves | Result under the proposed rule |
| --- | --- | --- |
| Editor snapshot: `enabled: true`, `user_ids: [u-104]`, `group_ids: []` | Requested editor configuration is present | Checkpoint 1 passes only |
| Billing view: `grant` + `model`, two rows | Billing entries match the filters | Not access evidence |
| Client selection by `u-104` | Not yet observed | Ticket remains `pending verification` |

The expected output is therefore **pending verification**, not “authorized.” Changing the billing filter from `grant` to `charge` does not change that result.

### Group-grant variant: candidate path is not effective access

The companion **Access Tickets** article applies the same evidence boundary to a group grant. In its hypothetical example, model `M-204` has `enabled = true`, `groupIds = ["g-finance"]`, and `memberIds = []`; member `u-77` belongs to `g-finance`.

| Check | Result | Evidence status |
| --- | --- | --- |
| Model enabled | `true` | Editor snapshot |
| Group listed | `g-finance` | Editor snapshot |
| Member in listed group | Yes | Directory record |
| Candidate path under the article's editorial rule | Yes | Calculated, not a vendor policy |
| Client offers the model | Not observed | Unknown |
| Server allows the call | Not observed | Unknown |

Keep the ticket **pending verification** until a permitted client or server observation is recorded. Changing `groupIds` to `["g-legal"]` makes that specific finance route unlisted, but does not prove universal denial because direct grants or other groups may provide other routes.

![Diagram 1 — howto-monkeyai-model-authorization-evidence](howto-monkeyai-model-authorization-evidence-excalidraw-1.svg)

## Related notes

- [Golden cases for serialized payloads](../../../examples/softwaredevelopment/testing/example-golden-case-payload-regression-checks.md) — tests the editor-to-wire mapping, while this note focuses on the separate authorization evidence.

## References

- [DEV.to: MonkeyAI — A Billing 'Grant' Row Is Not Model Authorization](https://dev.to/jiwoowu364/monkeyai-a-billing-grant-row-is-not-model-authorization-odk)
- [DEV.to: MonkeyAI Access Tickets — What a Group Grant Does Not Prove](https://dev.to/andrewcooper578/monkeyai-access-tickets-what-a-group-grant-does-not-prove-5557)
- [MonkeyAI README: self-host setup and model access](https://github.com/chaitin/MonkeyAI/blob/1c519dd74bd790bde9ce1c561c6760c425aea3ce/README.md#self-host-monkeyai)
- [MonkeyAI model editor source](https://github.com/chaitin/MonkeyAI/blob/1c519dd74bd790bde9ce1c561c6760c425aea3ce/monkeyai/web/src/pages/admin/models-page.tsx#L319-L325)
- [MonkeyAI billing details source](https://github.com/chaitin/MonkeyAI/blob/1c519dd74bd790bde9ce1c561c6760c425aea3ce/monkeyai/web/src/pages/admin/billing-details-page.tsx#L88-L89)

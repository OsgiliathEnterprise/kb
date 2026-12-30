---
title: Rebuild MonkeyAI Model Editor State Field by Field, Not by ID Count
diataxis: How-to Guide
domain: ai-machine-learning
topic: model-access-administration
source: DEV.to Tech News
source_url: https://dev.to/yukihuang840/rebuilding-model-editor-state-check-each-id-against-its-source-list-g9b
date: 2026-12-29
keywords:
- knowledge-base
- model-access-administration
- ai-machine-learning
- how-to
---
# Rebuild MonkeyAI Model Editor State Field by Field, Not by ID Count

When reconstructing model-editor state from a stored record, preserve which source key each ID came from. Equal total ID counts can hide a direct-member grant moved into the group list, and a separate `enabled` flag cannot be represented by a combined ID pool.

## Apply the documented mapping literally

The cited editor source maps:

```text
group_ids -> groupIds
user_ids  -> memberIds
enabled   -> enabled
```

Each list defaults to `[]` when absent. Re-derive the fields independently and compare them as multisets, including duplicates, rather than comparing only the combined count.

## Hypothetical examples

| Case | Source record | Faulty copy | Why it fails |
| --- | --- | --- | --- |
| Base | `enabled=true`, `group_ids=[g-alpha,g-beta]`, `user_ids=[u-101]` | Correct mapping | Reference row |
| Merge bug | Same as base | `groupIds=[g-alpha,g-beta,u-101]`, `memberIds=[]` | Total remains 3, but `u-101` changed field |
| Enabled flip | `enabled=false`, same lists | Copy stores only ID lists | Cannot distinguish disabled from enabled |
| Missing list | `user_ids` absent | Reuses previous `memberIds=[u-101]` | Missing key must produce `[]`, not a stale value |

All records are hypothetical; no deployment data or code was executed for this note.

## Rebuild and verify

1. Snapshot the stored record with key presence and values, not only a merged ID set.
2. Derive `groupIds`, `memberIds`, and `enabled` separately.
3. Compare each field as a multiset against its source key.
4. Confirm absent keys become empty lists rather than `undefined` or prior values.
5. Fix the copy before drawing access conclusions.

A passing check validates only the editor mapping. It does not prove that a member can use the model: the cited source describes editor state, while the self-host guide separately describes member setup, model grants, sign-in, and client selection.

## References

- [Original field-mapping article](https://dev.to/yukihuang840/rebuilding-model-editor-state-check-each-id-against-its-source-list-g9b)
- [MonkeyAI model editor source at the cited revision](https://github.com/chaitin/MonkeyAI/blob/1c519dd74bd790bde9ce1c561c6760c425aea3ce/monkeyai/web/src/pages/admin/models-page.tsx#L319-L325)
- [Related KB: member and grant triage](howto-triage-monkeyai-member-model-grant.md)
- [Related KB: negative-control smoke test](howto-monkeyai-negative-control-smoke-test.md)

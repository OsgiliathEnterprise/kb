---
title: GitHub Actions Concurrency Is Not a Durable Queue
diataxis: Explanation
domain: developer-tools-practices
topic: workflow-automation
source: DEV.to Tech News
source_url: https://dev.to/reidmarlow/github-actions-concurrency-is-not-necessarily-a-queue-210m
date: 2026-12-29
keywords:
- knowledge-base
- workflow-automation
- developer-tools-practices
- explanations
---
# GitHub Actions Concurrency Is Not a Durable Queue

A concurrency group can limit overlap, but its default pending-run policy is not an unlimited first-in, first-out queue. According to GitHub's documentation, a group normally allows **one pending run**; an additional pending run **cancels the previous pending run**. Work that must execute sequentially without cancellation can opt in to **queuing**, which retains multiple runs in line.

This distinction matters because “do not overlap” and “retain every request” are different requirements.

## When replacement is appropriate

Coalescing pending runs is reasonable when only the latest state matters:

- rebuilding a static site from the current `main` branch;
- running a linter for the newest commit;
- deploying the latest desired configuration rather than every intermediate revision.

Cancellation of an in-progress run is a separate control. It is risky when the job has already performed external writes; a canceled deployment, migration, or invoice can leave partial work that needs reconciliation.

## When every request must be retained

Distinct customer exports, releases, invoices, and migrations each represent work that must happen. Replacing request B with request C loses an obligation even if executions never overlap. For these workloads, use retained queuing and keep a durable record of each operation outside the runner.

A retained queue still is not a delivery guarantee: runs can fail or be canceled, and a remote side effect can succeed before the runner loses its response. Give consequential operations a stable identity and make retries idempotent at the receiving system.

## Choose the group key and policy deliberately

Before changing workflow YAML, write down:

1. **Resource:** what must not be modified concurrently?
2. **Supersession:** can a newer request safely replace an older pending one?
3. **Recovery:** where can operators inspect and reconcile a failed external write?

Name the concurrency group after the protected resource. Using one group for unrelated environments creates unnecessary serialization; using different groups for workflows that touch the same resource allows unsafe overlap.

## References

- [Original DEV.to article](https://dev.to/reidmarlow/github-actions-concurrency-is-not-necessarily-a-queue-210m)
- [Official GitHub Actions concurrency documentation](https://docs.github.com/en/actions/concepts/workflows-and-actions/concurrency)
- [GitHub guide: control workflow concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency)

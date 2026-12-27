---
title: Why Scheduled Jobs Report Success Without Doing Work
diataxis: Explanation
domain: developer-tools-practices
topic: observability
source: DEV.to Tech News
source_url: https://dev.to/sunzzx/why-68-autonomous-cron-jobs-silently-stalled-and-the-3-patterns-that-fixed-them-4701
date: '2026-12-26'
keywords:
- knowledge-base
- observability
- developer-tools-practices
- explanations
---
# Why Scheduled Jobs Report Success Without Doing Work

An exit code of `0` proves only that the scheduler process exited cleanly. It does not prove that a provider call succeeded, that new experiment configurations ran, or that a job produced a useful artifact. The source article describes three concrete failure modes in a fleet of autonomous jobs.

![Diagram 1 — explanation-cron-silent-success-provider-and-config-deadlocks](explanation-cron-silent-success-provider-and-config-deadlocks-excalidraw-1.svg)

## Failure mode 1: provider errors hidden by fallback routing

The article reports `HTTP 402` credit-limit responses and `HTTP 429` rate limits during fallback routing. It proposes a small JSON cooldown cache (`llm_provider_cooldowns.json`) with a six-hour cooldown for `402` and ten minutes for `429`, plus live provider probing. A `200` response from `/v1/models` does not prove tool-calling support; the article used a real single-tool payload to detect an alias that rejected 19 tools.

## Failure mode 2: duplicate configuration hashes

Static hyperparameter presets produced the same hashes on every run. The job skipped all five rounds and still exited `0`. The fix was to pass `seen_hashes` into the generator and mutate real axes—`learning_rate`, `num_leaves`, `reg_lambda`, `l2_leaf_reg`, fold count, and `feature_mode`—until genuinely unseen configurations were produced. The outcome ledger then recorded real experiments and submissions rather than repeated skips.

## Failure mode 3: passive auditors without verifiable side effects

Some jobs printed recommendations instead of cloning repositories, running tests, or shipping artifacts. The article's corrective pattern is to require bounded, verifiable side effects: clone and reproduce before opening a PR, scan the full repository set, and verify live URLs. A zero-LLM sentinel can quarantine stale lock files and probe provider or port health.

## Detection checklist

- Log attempted, skipped, and completed work counts, not just the exit status.
- Alert on output deltas: unseen configs run, real tests pass, artifacts appear, or live URLs return `200`.
- Use a heartbeat or dead-man's-switch check for jobs that never start.
- Compare with the existing note [[explanation-silent-job-failure-success-signals-vs-outcome-checks]] for baseline output-volume comparison.

## References

- [DEV.to RSS article: 68 autonomous cron jobs silently stalled](https://dev.to/sunzzx/why-68-autonomous-cron-jobs-silently-stalled-and-the-3-patterns-that-fixed-them-4701)
- [Decim: Scheduled Job Troubleshooting — failure shapes and evidence checks](https://decim.dev/blog/scheduled-job-troubleshooting)

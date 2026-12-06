---
title: How to Size CI Parallel Workers From cgroup cpu.max Instead of a Fixed Constant
diataxis: How-to Guide
domain: developer-tools-practices
topic: ci-performance
source: DEV.to Tech News
source_url: https://dev.to/jeremy_longshore/size-ci-workers-from-cgroup-cpu-max-capped-at-4-2lbc
date: 2026-12-06
keywords:
- knowledge-base
- ci-performance
- developer-tools-practices
- how-to
---
# How to Size CI Parallel Workers From cgroup cpu.max Instead of a Fixed Constant

A CI job that hardcodes "run 4 parallel workers" is *assuming* 4 CPUs. When the container or runner it lands on is limited to fewer, the extra workers merely queue against a smaller CPU budget — CPU oversubscription that buys no speed. This note shows how to compute the worker count **at job start** from what the kernel actually grants, and when to refuse to guess and drop to one worker.

![Sizing decision flow](howto-size-ci-workers-from-cgroup-cpu-max.svg)

## Where Linux expresses the CPU budget

Two independent limits apply:

1. **CPU affinity** — the set of CPUs the process may run on: `len(os.sched_getaffinity(0))`.
2. **cgroup v2 quota** — each group can carry a `cpu.max` file holding `quota period` in microseconds. `200000 100000` means 200 ms CPU per 100 ms period = **2 CPUs**. The literal word `max` as the quota means "no limit". Groups nest, so the limit that matters often sits in a **parent** cgroup — you must read the whole chain from the job's own group up to the root.

## The sizing rule

The worker count is the minimum of four kinds of limit:

```python
CAP = 4

def select_workers(requested, affinity, membership, mounts, root):
    if requested < 1 or affinity < 1:
        raise ValueError("invalid worker ceiling or CPU affinity")
    return min(CAP, requested, affinity, *quota_limits(membership, mounts, root))
```

- The caller's value is a **ceiling, not a target**: asking for 8 on a budget of 2 gets 2.
- A hard cap of 4 clamps explicit values above 4 (kept from the old shell default).
- Affinity comes from `len(os.sched_getaffinity(0))`.
- Every *finite* `cpu.max` quota on the walk to the root is included.

## Quota parsing must be strict

```python
def quota_workers(value: str) -> int | None:
    fields = value.split()
    if len(fields) != 2:
        raise ValueError("malformed CPU quota")
    period = positive(fields[1])
    return None if fields[0] == "max" else max(1, positive(fields[0]) // period)
```

Fractions round **down** with a floor of one: `250000 100000` → 2 workers, `50000 100000` → 1. Empty, `max`-only, zero, negative, non-integer and zero-period values raise an error — they are **never read as unlimited**. An error drops the job to one worker, never to unlimited.

## Layout checks before reading anything

`quota_limits` refuses to walk unless the topology is unambiguous:

- `/proc/self/cgroup` must be **exactly one line** of the form `0::/path` — this rejects cgroup v1 and hybrid layouts.
- Membership of `/` (root) is refused, because root membership may hide an ancestor quota.
- `/proc/self/mountinfo` must show **exactly one** cgroup2 mount, at `/sys/fs/cgroup`, with its own root at `/`. Zero or several mounts mean ancestors are hidden or ambiguous.

Only then does it walk from the leaf cgroup toward the root, reading each `cpu.max`. The root carries no `cpu.max` on native Linux, so the walk stops there.

## Shell wiring and failure behaviour

```bash
CHILDREN="$(python3 scripts/dev/mutation_workers.py --max-children "${MUTMUT_CHILDREN-4}")"
WG_FAST=1 mutmut run --max-children "$CHILDREN"
```

- Use `${VAR-4}`, **not** `${VAR:-4}`: with `:-`, a set-but-empty variable silently becomes 4; with `-`, the empty value reaches the helper and is refused as an invalid explicit ceiling *before* staging.
- The helper prints only the bare number to stdout (the shell captures it); diagnostics go to stderr as `mutation-workers: N worker(s), REASON; cap C`, so the job log shows the chosen count **and why**.
- Any `AttributeError`, `OSError`, `UnicodeError`, `ValueError` or `IndexError` during detection, and any non-Linux platform, yields one worker with the reason `"unknown CPU topology; conservative fallback"`.

## Rejected alternatives

| Alternative | Why it fails |
| --- | --- |
| Change the constant to 2 | Still a hardware guess: right on a 2-CPU runner, idle on a bigger one, oversubscribes a 1-CPU runner. |
| Enforce a CPU limit inside the script | The runner's own cgroup already enforces it; the script only needs to stop requesting more fanout than the visible quota. Sizing observes capacity **at startup only** — it does not reserve CPU or account for competing jobs. |
| Guess when the layout looks familiar | Cgroup v1, hybrid layouts, ambiguous mounts, hidden mount ancestors and root membership all produce one worker with a stated reason. Fewer workers there is *intended* — a wrong guess in the other direction is exactly the oversubscription being removed. |

## Test checklist (fake cgroup tree in a temp directory)

- Affinity bounds the result: ceiling 4 on affinity 2 → 2.
- Hard cap bounds the result: ceiling 8 on affinity 32 → 4.
- Ceiling honored: request 1 → 1.
- Malformed or missing quotas are never read as unlimited.

Also worth tracking: hash the helper into the CI gate's evidence envelope, so editing it invalidates earlier gate evidence.

## Process lessons from the same change

- The change sat staged and uncommitted in a `/tmp` worktree for **18 days** — work that lives only in a scratch directory is invisible to every other session and to CI.
- Two review comments caught overstated claims ("4 was the existing cap" — it was only a shell *default*; and an assertion that a verification harness passed without output). Re-run any claimed verification **on the exact head commit** and attach the output.

## References

- **Original article (DEV.to):** [Size CI Workers From cgroup cpu.max, Capped at 4](https://dev.to/jeremy_longshore/size-ci-workers-from-cgroup-cpu-max-capped-at-4-2lbc)
- **cgroup v2 admin guide:** [Kernel documentation](https://docs.kernel.org/admin-guide/cgroup-v2.html)
- **mutmut (mutation testing runner):** [GitHub](https://github.com/boxed/mutmut)

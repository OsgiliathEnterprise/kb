---
title: 'Silent Parser Failures: Wrong Output with a Success Exit Code'
diataxis: Explanation
domain: software-development
topic: testing
source: DEV.to Tech News
source_url: https://dev.to/minglun_liu_a9d7119539d46/exit-code-0-wrong-answer-the-silent-parser-failure-hiding-in-my-max-flow-solver-4n0o
date: 2026-12-20
keywords:
- knowledge-base
- testing
- software-development
- explanations
---
# Silent Parser Failures: Wrong Output with a Success Exit Code

The most dangerous defect class is not "crashes on bad input" — crashes are visible. It is **wrong
output with a success exit code and no signal anywhere**: a grader, CI job, or downstream script
cannot tell the run apart from a correct one. A measured case study on a 117-line Dinic max-flow
solver (standard library only) shows exactly how this class forms, survives every well-formed test,
and how to catch it by auditing error paths on purpose.

## The mechanism: `zip()` truncates to the shortest slice

The contest format reads multiple networks back-to-back from one file: header `n m`, then `m` edge
triples `u v capacity`. The parser tokenized the whole file to integers and built edge lists with
sliced `zip()`:

```python
end = pos + 3 * m
edges = list(zip(nums[pos:end:3], nums[pos + 1:end:3], nums[pos + 2:end:3]))
```

`zip` stops at the shortest input — that is the whole bug. Feed a network whose last edge is missing
its capacity:

```text
3 2
0 1 5
1 2
```

Header says `m = 2`, so `end = pos + 6`, but only 5 integers remain. The three slices have lengths
2, 2, 1; `zip` quietly drops the partial edge; the solver computes max flow of a **different,
smaller graph** and prints `0`. Measured: `exit_code=0`, `stdout: 0`, empty stderr. The intended
graph's answer is 5. Same exit code and output shape as the valid case — the failure is invisible.

## The full failure taxonomy (all measured, not hypothetical)

| Malformed input | Measured behavior | Danger |
|---|---|---|
| Truncated last edge | `0`, **exit 0**, empty stderr | **Silent wrong answer** — answers a different question |
| Negative node id (`0 -1 5`) | Hangs; harness kills at 5 s (exit 124) | Timeout, no partial output; Python's negative indexing wraps `head[-1]` to the last node and corrupts the level graph |
| Out-of-range id (`1 2 5` with n=2) | `IndexError` at `nxt[ec] = head[v]`, exit 1 | Loud, but… |
| Trailing lone integer after last network | `IndexError` reading `n, m`, exit 1 | Loud, but… |
| Same trailing-token case | The `5` for the earlier valid network was **computed correctly, then discarded** | Last two take the whole file's answers with them |

The last two share a second design flaw: output is written only after `solve()` returns the complete
answer string, so one malformed network discards every earlier, perfectly valid network's answer in
the same file.

## Why the bug survived every test anyone ran

The contest's hidden tests are valid-format, so the solver would probably have scored fine. Every
test ever run was well-formed — the happy path cannot exercise the parser's boundary behavior. This
generalizes across agent-built repos: a test suite that never actually runs but reports green, a
deploy script that swallows a failed step, a parser that drops the record it could not read.

## The defence: audit error paths, then validate before computing

The fix is 9 lines in front of an untouched Dinic core:

1. **Header complete** — at least 2 tokens remain before reading `n, m`.
2. **Token count sufficient** — `end = pos + 3*m` must not exceed remaining tokens; a short file is
   an error, not a smaller graph.
3. **Ids and capacities in range** — every `u, v ∈ [0, n)` and capacity ≥ 0, checked *before* any
   `head[]` indexing.
4. **Reject explicitly** — raise `ValueError` naming the network index, so the signal points at the
   bad network instead of vanishing.
5. **Pin the evidence** — keep all five cases (valid, truncated, negative id, out-of-range, trailing
   token) as regression tests: malformed inputs must raise; the valid case must still print `5`.

The audit that found the suspects did not "automatically detect" the bugs — it pointed a human at
the error paths; feeding truncated, negative, and out-of-range input and recording measured exit
codes turned suspicion into evidence. Two honesty notes worth imitating in any audit tooling: an
unverifiable claim from an earlier status note ("200 random graphs cross-checked against
Edmonds-Karp", no script or log surviving) was marked **UNVERIFIED** rather than reused as evidence,
and the pinned source SHA-256 was recorded in the audit report.

## Diagram

![loud vs silent failure taxonomy](silent-parser-failure-taxonomy.svg)

## References

- Original post: [Exit code 0, wrong answer: the silent parser failure hiding in my max-flow solver](https://dev.to/minglun_liu_a9d7119539d46/exit-code-0-wrong-answer-the-silent-parser-failure-hiding-in-my-max-flow-solver-4n0o)
- Related in this vault: [Golden-case payload regression checks](../../../examples/softwaredevelopment/testing/example-golden-case-payload-regression-checks.md), [Flaky retry masking](../../../how-to/softwaredevelopment/testing/howto-detect-and-surface-flaky-playwright-tests.md)

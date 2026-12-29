---
title: Measure whether compressed test logs actually shorten agent bug fixes
diataxis: How-to Guide
domain: developer-tools-practices
topic: verification-evaluation
source: DEV.to Tech News
source_url: https://dev.to/mm_tamur/how-much-does-a-shorter-test-log-actually-save-during-a-bug-fix-5097
date: '2026-12-29'
keywords:
- knowledge-base
- verification-evaluation
- developer-tools-practices
- how-to
---
# Measure whether compressed test logs actually shorten agent bug fixes

A shorter test report is not automatically a cheaper repair. The report may omit the assertion or stack frame the agent needs, forcing a recovery request. Measure the complete repair episode, including retrieval, cache effects, output tokens, and wall time.

The source article is an AI-generated write-up with a disclosure; its numbers should be treated as a small, pinned benchmark rather than a general performance guarantee. The public FailRecall v0.5.0 benchmark repository reports the same measurements and limitations.

## 1. Reproduce a known failure

Use a disposable checkout with a real regression test:

1. Verify the test passes on the fixed revision.
2. Restore only the previous implementation file while keeping the new test unchanged.
3. Require the test to fail with a nonzero exit status.
4. Keep the edit location constrained so the experiment tests log quality rather than open-ended repository navigation.

The benchmark uses one-character changes in `fastify-plugin` and `more-itertools`.

## 2. Compare raw, compressed, and recovery-enabled output

Run the same model and harness with raw output, FailRecall 0.5, and RTK 1.4.0. If the agent asks for the full report, execute that recovery path and count it as part of the episode.

The pinned two-task results were:

| Task | Raw input | FailRecall input | RTK input |
|---|---:|---:|---:|
| Hyphenated plugin name | 4,547 | 4,250 | 4,330 |
| Falsey validator | 4,068 | 4,022 | 3,989 |
| Total, including cache | 8,615 | 8,272 | 8,319 |

All six reruns passed after one constrained edit. FailRecall used 47 fewer input tokens than RTK across both tasks, which is too small a difference to declare a winner. Wall time was 43.05 seconds for raw, 51.03 for FailRecall, and 56.33 for RTK in the published table.

## 3. Separate log-token savings from total-input savings

In a separate six-report replay, FailRecall reduced log tokens from 9,975 to 3,233, a 67.6% reduction. One large nested Node report accounted for most of that benefit; excluding it reduces the saving to 33.1%.

The two constrained repair tasks reduced total model input by only about 4.0%. The denominators are different: log-only tokens, total input across two turns, system context, cached reads and writes, and recovery all affect the result. Do not combine them into one headline percentage or infer billing savings.

## 4. Reproduce the measurement

From a FailRecall v0.5.0 checkout, the public benchmark documents these reproduction entry points:

```bash
python -m tests.upstream ../repos ../captures
python -m tests.repair ../repos --agent opencode
```

For captured logs, replace `full.log` with the file to inspect, then use mode-aware compression and token comparison:

```bash
failrecall compress --mode standard full.log > standard.log
failrecall compress --mode auto full.log > auto.log
failrecall compare full.log auto.log --tokens
```

The repair harness may use model quota and send public logs or source snippets to the selected provider. Use only logs you are authorized to share.

## Evaluation checklist

- Pin the tool, model, agent, and test revisions.
- Record input and output tokens on every turn, including cache fields.
- Count full-log recovery requests separately.
- Require unchanged tests to pass after the edit.
- Report failed repairs as failures, not as zero-cost successes.
- Keep log-only and total-input measurements distinct.

## References

- [Original DEV.to article — How much does a shorter test log actually save during a bug fix?](https://dev.to/mm_tamur/how-much-does-a-shorter-test-log-actually-save-during-a-bug-fix-5097)
- [FailRecall v0.5.0 public benchmark — repairs, replay data, and reproduction commands](https://github.com/tamurtariq/failrecall/tree/v0.5.0/benchmarks/v0.5)

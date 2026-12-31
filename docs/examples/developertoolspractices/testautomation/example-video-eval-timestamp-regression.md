---
title: Video Evaluation Timestamp Regression Fixtures
diataxis: Example
domain: developer-tools-practices
topic: test-automation
source: DEV.to Tech News
source_url: https://dev.to/thomasdolgos/same-detections-different-timestamps-a-regression-test-for-video-evals-1m1l
date: '2026-12-30'
keywords:
- knowledge-base
- test-automation
- developer-tools-practices
- examples
---
# Video Evaluation Timestamp Regression Fixtures

A regression test can isolate timestamp handling in a video-evaluation scoring rule without calling a video model. Hold the detections fixed and change only their timestamps. This is a reusable test-design example, not a reported production defect.

## Fixture design

- Use four fabricated, non-overlapping person detections with fixed boxes, labels, order, and confidence `0.99`.
- Require three over-limit samples and no more than `0.75` seconds between neighboring samples.
- Vary only the sample times to test sustained-event grouping and the inclusive gap boundary.

| Sample times (seconds) | Expected review candidates | Observed in synthetic test |
|---|---:|---:|
| 0.40, 0.60, 0.80 | 1 | 1 |
| 0.40, 1.40, 1.60 | 0 | 0 |
| 0.25, 1.00, 1.25 | 1 | 1 |
| 0.25, 1.001, 1.251 | 0 | 0 |

The first row is the positive control and returns the interval `0.40–0.80`. The second row splits into runs of one and two samples, so neither qualifies. The last two rows pin down the inclusive `0.75`-second boundary: a `0.75`-second gap qualifies, while `0.751` seconds does not.

## Negative control

In a disposable copy, disable only the gap rule. The happy path still passes, but both negative cases incorrectly produce candidates; in the source's synthetic check, all four fixtures yielded one candidate in the modified copy. A happy-path-only test would miss this regression.

## Interpretation limits

A candidate is not a verdict about a video generator. Detectors can double-count, and the data do not establish what happened between samples. Zero candidates means only that the rule found none, not that the clip passed. The source article is AI-generated and presents a hypothetical scoring regression with a synthetic example, not a model-performance measurement.

## References

- [Original DEV.to article: Same detections, different timestamps — a regression test for video evals](https://dev.to/thomasdolgos/same-detections-different-timestamps-a-regression-test-for-video-evals-1m1l)

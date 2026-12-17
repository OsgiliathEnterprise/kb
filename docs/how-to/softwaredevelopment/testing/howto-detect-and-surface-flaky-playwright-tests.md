---
title: How to Detect and Surface Flaky Playwright Tests Before They Hide Behind Green
  Builds
diataxis: How-to Guide
domain: software-development
topic: testing
source: DEV.to Tech News
source_url: https://dev.to/zain_qa_automation/my-playwright-build-was-green-with-5-flaky-tests-in-it-33io
date: 2026-12-17
keywords:
- knowledge-base
- testing
- software-development
- how-to
---
# How to Detect and Surface Flaky Playwright Tests Before They Hide Behind Green Builds

A Playwright run with retries enabled exits with code **0** even when tests fail on the first attempt and only pass on a retry — Playwright reports them as `flaky`, and flaky tests **do not fail the run**. The author ran one deliberately flaky test 20 times with `--retries=2`: 5 runs failed first and passed on retry, yet the process exited 0. In CI, exit code 0 means a green tick, so real timing bugs passed silently; the only trace was the word "flaky" buried in a report.

![How retries mask flaky tests](flaky-retry-masking.svg)

## Measured evidence (Playwright 1.63.0, Chromium headless, Node 22, 4 workers)

The test counts 12 product cards on a page that appears after a **random 0–3 s delay** (`?flaky=1`). Three wait strategies, 20 runs each, no retries:

| Strategy | Passed | Failed |
|---|---|---|
| A: `page.waitForTimeout(1000)` then count once | 8 | 12 |
| B: `expect(...).toHaveCount(12, { timeout: 2000 })` | 15 | 5 |
| C: `expect(...).toHaveCount(12)` (default 5 s) | 20 | 0 |

With `--retries=2`, retries "rescued" most failures — but at a cost: **86 browser attempts for 60 results**, and in a larger run 2 retries made the suite **39–50% slower**. Test B alone: `expected 15, flaky 5, unexpected 0, exit 0` — five hidden failures in a green build.

## Step 1 — Make flaky tests fail the build where it matters

Playwright has a CLI flag (confirmed in the official CLI docs) that flips flaky results into a non-zero exit:

```bash
npx playwright test --retries=2 --fail-on-flaky-tests
```

Same test B, 20 runs: `8 flaky, 0 failed, exit code 1` — the build goes red and someone has to look. Do **not** enable it blanket-wise: on a main-branch pipeline, a flaky test blocking a hotfix is worse than the flake itself. Use it surgically:

- In a **nightly job** that runs the suite with `--repeat-each` to hunt flakes on purpose.
- On **pull requests that add or change tests**, so a new flaky test cannot sneak in green.

## Step 2 — Turn the JSON report into a fix list

The JSON reporter already records per-test `status` (`expected` | `unexpected` | `flaky`) and a `results` array with one entry per attempt. Aggregate it:

```js
// flaky-report.js: node flaky-report.js results.json
const fs = require('fs');
const report = JSON.parse(fs.readFileSync(process.argv[2] || 'results.json', 'utf8'));
const rows = {};
function walk(suite) {
  for (const spec of suite.specs || []) {
    for (const t of spec.tests) {
      const r = (rows[spec.title] ||= { flaky: 0, failed: 0, passed: 0, attempts: 0 });
      r.attempts += t.results.length;
      if (t.status === 'flaky') r.flaky++;
      else if (t.status === 'unexpected') r.failed++;
      else if (t.status === 'expected') r.passed++;
    }
  }
  for (const child of suite.suites || []) walk(child);
}
report.suites.forEach(walk);
console.table(rows);
const s = report.stats;
console.log(`expected ${s.expected}, flaky ${s.flaky}, unexpected ${s.unexpected}, ${(s.duration / 1000).toFixed(1)} s`);
```

Run and inspect:

```bash
FLAKY=1 npx playwright test --repeat-each=20 --retries=2 --reporter=json > results.json
node flaky-report.js results.json
```

Post the table to the team channel weekly or track counts over time — a **rising flaky count is an early-warning signal** that the environment or the waits are degrading. (The walker handles nested `describe` blocks, but the author only tested it on a flat report — verify against your own report shape.)

## Step 3 — Fix the actual cause in the test

Neither change fixes anything; they only stop flakes from hiding. For timing-induced flakes:

1. **Wait for a condition, not for a time.** Web-first assertions (`toHaveCount`, `toBeVisible`, `toHaveText`) poll until pass or timeout — strategy C never failed while the hard wait failed 60% of runs (64% in the 80-run replication).
2. **Size timeouts from measured CI latency**, not your laptop — strategy B shows what a too-short limit does (29% failure despite using the right method).
3. **Keep retries, but pair them with Step 1 or Step 2** so retries buy time instead of silence.

## Caveats

Single static page, one flake cause (random load time), Chromium only, 20 runs/cell in this post — percentages are rough, suite timings from a cloud container. Shared test data, test order, layout shifts and external services are other flake causes not covered here.

## References

- [My Playwright Build Was Green With 5 Flaky Tests in It (DEV.to)](https://dev.to/zain_qa_automation/my-playwright-build-was-green-with-5-flaky-tests-in-it-33io)
- [Playwright CLI docs (--fail-on-flaky-tests)](https://playwright.dev/docs/test-cli)
- [Playwright retries docs](https://playwright.dev/docs/test-retries)
- [Flaky Tests: Causes, Fixes, and What We Measured (aitestingguide.com)](https://aitestingguide.com/flaky-tests/)

---
title: Attach and Verify Human Feedback on MLflow Traces from TypeScript (Two-Trace
  Readback Test)
diataxis: How-to Guide
domain: ai-machine-learning
topic: ml-ops
source: DEV.to Tech News
source_url: https://dev.to/gde/write-human-feedback-to-an-mlflow-trace-from-typescript-and-read-it-back-4696
date: 2026-12-09
keywords:
- knowledge-base
- ml-ops
- ai-machine-learning
- how-to
---
# Attach and Verify Human Feedback on MLflow Traces from TypeScript (Two-Trace Readback Test)

Goal: write a human assessment onto **one** MLflow trace from a TypeScript application and prove by readback that it landed on that trace and nowhere else. The procedure matters more than the API call: the author's method `MlflowClient.prototype.logFeedback` existed upstream (their own merged PR) yet returned `undefined` at runtime — because the **installed npm package version**, not the server version, determines which methods your application can call (`@mlflow/core@0.4.0` → `undefined`, `@mlflow/core@0.5.0` → `function`; server was MLflow 3.18.0, whose version numbering is independent of the TS package's).

## 1. Start a local tracking server and seed two persisted runs

Two independent root spans, both completed *before* the TypeScript client touches them — only one will receive feedback (the control trace catches the error class "valid data attached to the wrong object").

```bash
python -m venv .venv
source .venv/bin/activate
pip install "mlflow==3.18.0"
mlflow server --host 127.0.0.1 --port 5000 \
  --backend-store-uri sqlite:///feedback-demo.db
```

```python
import mlflow

mlflow.set_tracking_uri("http://127.0.0.1:5000")
mlflow.set_experiment("synthetic-policy-feedback")
ids = []
for case in ["reviewed", "untouched"]:
    with mlflow.start_span(name=case) as span:
        span.set_inputs({"fixture": case})
        span.set_outputs({"requiresApproval": True})
        ids.append(span.trace_id)

mlflow.flush_trace_async_logging()   # traces must be persisted before readback
print(*ids, sep="\n")
```

Keep the two IDs in printed order and fetch both traces before continuing — if that read fails, diagnose persistence or the tracking URI first, or a setup error will masquerade as an assessment-API problem.

## 2. Inspect what the consumer actually installed

The example in a tagged *server* repository tells you what the source tree contains; the **installed npm artifact** determines what your app can call. Pin exactly and probe the prototype:

```bash
npm install --save-exact @mlflow/core@0.5.0
node -e 'const { MlflowClient } = require("@mlflow/core"); console.log(typeof MlflowClient.prototype.logFeedback)'
```

If an editor autocompletes the method but the runtime prints `undefined`, check the lockfile and the copy resolved by the application process **before** debugging the endpoint.

## 3. Write one assessment, then read both traces with a fresh client

```javascript
import assert from "node:assert/strict";
import { AssessmentSourceType, MlflowClient, createAuthProvider } from "@mlflow/core";

const [reviewed, untouched] = process.argv.slice(2);
const trackingUri = "http://127.0.0.1:5000";
const openClient = () => new MlflowClient({
  trackingUri,
  authProvider: createAuthProvider({ trackingUri })
});

await openClient().logFeedback({
  traceId: reviewed,
  name: "policy_fidelity",
  value: true,
  source: { sourceType: AssessmentSourceType.HUMAN, sourceId: "synthetic-reviewer" },
  rationale: "Fixture preserves the approval condition."
});

const reader = openClient();                       // fresh client forces real readback
const a = await reader.getTraceInfo(reviewed);
const b = await reader.getTraceInfo(untouched);
assert.equal(a.assessments.length, 1);
assert.equal(a.assessments[0].name, "policy_fidelity");
assert.equal(a.assessments[0].source.sourceId, "synthetic-reviewer");
assert.equal(a.assessments[0].value, true);
assert.equal(b.assessments.length, 0);              // control trace stays clean
```

Why each assertion is there:

- **Fresh client for reads** — proves the feedback crossed the wire, not just a client-side cache.
- **Assert `source.sourceId` and `value`, not just the count** — a count of one survives a serialization bug that drops exactly the information a reviewer supplied.
- **Control trace asserted to have zero assessments** — a system can record feedback successfully and still attach it to the wrong run.

## 4. Design consequences for a real review UI

- Capture the **trace id when rendering the answer** and pass that same id with the feedback form. Looking up the "latest trace" at button-click time is a race the moment two answers are open.
- Keep the two-trace control test in **CI** — it is small and gives that design decision a concrete regression check.
- Scope: this covers the open-source tracking-server path; a Databricks Unity Catalog assessment workflow has a different API boundary.

## Related
- [[explanation-mgraph-multi-level-graph-training-observability]] — observability discipline on the training side
- [[howto-self-hosted-fine-tuning-vs-frontier-icl-crossover]] — another "verify what is actually installed/deployed, not what the docs say" story

## References

- [Write Human Feedback to an MLflow Trace from TypeScript and Read It Back (DEV.to, GDE post)](https://dev.to/gde/write-human-feedback-to-an-mlflow-trace-from-typescript-and-read-it-back-4696)
- [Merged TypeScript contribution: mlflow/mlflow PR #25169](https://github.com/mlflow/mlflow/pull/25169)
- [MLflow GenAI assessments / feedback documentation](https://mlflow.org/docs/latest/genai/assessments/feedback/)

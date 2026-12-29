---
title: 'From Nine Hours to One: Rethinking How Netflix Runs Machine Learning on Its
  Catalog'
diataxis: Explanation
domain: ai-machine-learning
topic: ml-ops
source: Netflix Technology Blog
source_url: https://netflixtechblog.com/from-nine-hours-to-one-rethinking-how-netflix-runs-machine-learning-on-its-catalog-3c697eeed4e4
date: '2026-12-29'
keywords:
- knowledge-base
- ml-ops
- ai-machine-learning
- explanations
---
# From Nine Hours to One: Rethinking How Netflix Runs Machine Learning on Its Catalog

Netflix's CPD Suite (Content Promotion and Distribution) shows why a slow media-ML pipeline may be limited by platform waiting rather than model computation. The article's central measurement was that only **39%** of a typical run was compute; the rest was scheduling, dependency-chain waiting, and repeated work.

![CPD Suite request flow and platform guarantees](netflix-cpd-suite.svg)

## Measure wall clock before optimizing a model

For a 45–60 minute episode, the previous platform had a median end-to-end turnaround of **9 hours 10 minutes**, including **3 hours 35 minutes** of compute. The 95th percentile was nearly **25 hours**. Netflix separated wall-clock time from compute time and found that job duration dashboards hid the waiting between jobs.

The redesign therefore skipped work instead of first making the models faster. The same models later produced about **9× faster typical turnaround**, about **19× faster slowest runs**, and a p95 of **1 hour 18 minutes**. Compute improved about **4×**; of roughly eight hours saved on a typical run, about **5 hours 25 minutes** was waiting—two-thirds of the saving.

## Request path and operational guarantees

1. The media asset platform and a Conductor workflow resolve the affected episodes and video files and build a typed request.
2. A thin FastAPI gateway validates each algorithm's strongly typed route, decides whether work is needed, triggers Maestro, and immediately acknowledges the request. There is no generic `POST /invoke` route.
3. Maestro runs the workflow DAG; Metaflow steps run lightweight CPU work on Titus pods and inference on shared GPU infrastructure.
4. Results go to object storage, and a completion event returns to the waiting Conductor workflow. A correlation ID follows the request through gateways, workflows, steps, and results; lifecycle events go to Kafka and are stored in Iceberg for tracing.
5. Every request must end in exactly one of **SUCCEEDED**, **FAILED**, or **CANCELLED**, including explicit failure paths rather than silent timeouts.

## Mechanisms that removed waiting

- **Cheap caching before GPU scheduling:** the key is flow name, asset version, and code version. Code version covers logic, model weights, and prompts. A hit retags an earlier successful run and avoids requesting GPU pods; a miss recomputes.
- **Reusable building blocks:** shot-boundary detection and CLIP embeddings can be separate cached flows shared by downstream pipelines.
- **Season-request coalescing:** at most one run and one pending request per algorithm/season. Only a superset replaces the pending request; running work is never killed, and displaced callers receive CANCELLED rather than silence.
- **Bounded GPU memory:** preprocessing moved inside the model actor, dropping frames before they leave it. A separate Ray preprocessing stage had allowed full-resolution and floating-point frames to accumulate and hit OOM at about 50,000 frames.
- **Isolated pull-request environments:** namespaced deployments let each PR test a complete platform copy on real assets before merge, making the caching and coalescing changes safer to iterate on.

## Results and caveats

The comparison used the same models over the same period and only 45–60 minute episodes, so it is a like-for-like platform comparison rather than a universal benchmark. A follow-up artwork-pipeline rewrite brought the median to about **20 minutes** and shipped in two days after isolated real-asset testing; that additional model-side work is separate from the initial platform result.

## References

- [Netflix Technology Blog: From Nine Hours to One](https://netflixtechblog.com/from-nine-hours-to-one-rethinking-how-netflix-runs-machine-learning-on-its-catalog-3c697eeed4e4)
- [Netflix Maestro workflow orchestrator](https://github.com/Netflix/maestro)
- [Netflix Metaflow](https://github.com/Netflix/metaflow)
- [Ray Data documentation](https://docs.ray.io/en/latest/data/data.html)

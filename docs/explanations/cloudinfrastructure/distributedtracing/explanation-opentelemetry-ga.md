---
title: OpenTelemetry Graduates to CNCF General Availability
diataxis: Explanation
domain: cloud-infrastructure
topic: distributed-tracing
source: The New Stack
source_url: https://thenewstack.io/opentelemetry-hits-general-availability/
date: 2026-05-23
keywords:
- knowledge-base
- distributed-tracing
- cloud-infrastructure
- explanations
---
# OpenTelemetry Graduates to CNCF General Availability

## Overview

OpenTelemetry reached **CNCF Graduated status in May 2026**. The CNCF announcement was published on May 21; the CNCF project page currently lists May 11, so the exact day depends on which CNCF page is cited. The project was formed in May 2019 through the merger of OpenTracing and OpenCensus.

Graduation is a CNCF maturity milestone based on production adoption, governance, community health, security, API stability, documentation, and a TOC review. It should not be read as a claim that every OpenTelemetry component or semantic convention has the same stability level.

## What the Graduation Covers

The CNCF retrospective describes several concrete developments:

- Standardized APIs, language SDKs, specifications, and the OpenTelemetry Collector provide a common telemetry path instead of vendor-specific instrumentation libraries.
- Traces, logs, and metrics have reached general availability; profiling was added as a new OpenTelemetry signal.
- An independent security audit and a formal governance review supported graduation. The CNCF announcement names Emily Fox and Davanum Srinivas as TOC sponsors; the retrospective links the TOC application at `cncf/toc#1739`.
- The ecosystem includes the Collector, OpAMP, the Kubernetes Operator, Weaver, Arrow, and zero-code instrumentation through the OpenTelemetry Injector.

These are project-level milestones, not a guarantee that a particular vendor integration or GenAI convention is stable.

## Adoption and Project Health

The CNCF announcement reported **more than 12,000 contributors**, participation from **more than 2,800 companies**, and hundreds of maintainers. It also described OpenTelemetry as the CNCF project with the **second-highest velocity, behind Kubernetes**.

The CNCF project page currently shows different LFX Insights metrics: **31,809 total contributors** and **4,591 contributing organizations**. These figures measure a different, changing project-health dataset and should not be mixed with the May announcement without labeling the source and date.

| Source | Metric |
| --- | --- |
| CNCF graduation announcement | 12,000+ contributors; 2,800+ companies; hundreds of maintainers |
| CNCF project page / LFX Insights | 31,809 total contributors; 4,591 contributing organizations |

The same CNCF announcement reported **more than 1.36 billion JavaScript API downloads** and **more than 1.3 billion Python API downloads** in the preceding twelve months, with both packages setting monthly records. It also says **Profiles is now officially alpha**, so profiling should not be treated as GA merely because traces, logs and metrics are GA.

## Why Standardization Matters

Before a common telemetry standard, switching observability vendors could require replacing instrumentation libraries and rewriting telemetry code. OpenTelemetry reduces that switching cost by standardizing the collection and export layer. Competition can then move toward analysis, developer experience, and workload-specific observability rather than proprietary data formats.

For AI and agentic systems, the CNCF retrospective highlights agentic workflows as an area covered by **emerging generative AI semantic conventions**. The official GenAI semantic-conventions page has moved to a dedicated repository; implementation work should therefore check the current specification and stability status rather than relying on an old attribute list.

## Architecture Overview

```mermaid
flowchart LR
    SDK[Application instrumentation SDKs and agents] -->|OTLP traces, metrics, logs| Collector[OpenTelemetry Collector]
    Collector -->|Receive, process, batch, and export| Backend[Observability backends]
```

The Collector provides a vendor-agnostic way to receive, process, and export telemetry. Applications can instrument through SDKs or auto-instrumentation, while the Collector can centralize handling such as batching and export.

## Challenges for Adopters

The New Stack coverage and the CNCF retrospective still point to operational work after graduation:

- SDK, Collector, exporter, propagator, and semantic-convention choices add complexity.
- Specification evolution requires compatibility and upgrade planning.
- Instrumentation overhead and telemetry cost need measurement at large scale.
- Agentic workloads need current, workload-specific semantic conventions and privacy-conscious instrumentation.

## Summary

OpenTelemetry's CNCF graduation is a significant production-adoption and governance milestone. Its main practical value is a common instrumentation and export layer that can reduce vendor lock-in. Adoption should still be evaluated component by component, especially for emerging GenAI and agentic workflows.

## References

- [The New Stack: OpenTelemetry graduates into the AI infrastructure era](https://thenewstack.io/opentelemetry-hits-general-availability/)
- [CNCF: OpenTelemetry graduation announcement, May 2026](https://www.cncf.io/announcements/2026/05/21/cloud-native-computing-foundation-announces-opentelemetrys-graduation-solidifying-status-as-the-de-facto-observability-standard/)
- [CNCF: OpenTelemetry has graduated… now what?](https://www.cncf.io/blog/2026/08/31/opentelemetry-has-graduated-now-what-2/)
- [CNCF project page and current LFX Insights metrics](https://www.cncf.io/projects/opentelemetry/)
- [npmx: OpenTelemetry JavaScript API downloads](https://npmx.dev/package/@opentelemetry/api)
- [PyPI Stats: OpenTelemetry Python API downloads](https://pypistats.org/packages/opentelemetry-api)
- [OpenTelemetry Profiles — alpha](https://opentelemetry.io/blog/2026/profiles-alpha/)
- [OpenTelemetry Collector documentation](https://opentelemetry.io/docs/collector/)
- [OpenTelemetry GenAI semantic conventions — current location](https://opentelemetry.io/docs/specs/semconv/gen-ai/)
- [OpenTelemetry concepts](https://opentelemetry.io/docs/concepts/)

---
title: 'Subminute CI at Monorepo Scale: Moab''s Four Themes (Parallelism, Caching,
  Hardware, Elimination)'
diataxis: Explanation
domain: developer-tools-practices
topic: ci-performance
source: HackerNews
source_url: https://engineering.moab.com/posts/subminute-ci/
date: 2026-12-03
keywords:
- knowledge-base
- ci-performance
- developer-tools-practices
- explanations
---
# Subminute CI at Monorepo Scale: Moab's Four Themes (Parallelism, Caching, Hardware, Elimination)

Moab (an ERP vendor for equipment businesses) migrated its entire codebase to a monorepo over one weekend in August 2026 and brought **median CI time under 1 minute** — 58.6 s per their Datadog dashboard — then held it there while the test count grew to ~280 % of the starting level with runtime staying between ~90–130 %. The contrast is stark: running the same initial pytest + xdist setup on stock GitHub Actions runners, the first run **timed out after 3 hours**. Their stack: AWS, Terraform, Python, Flask, SQLAlchemy, Postgres, React.js + TypeScript.

The post frames fast CI as an internal diagnostic: lowering it requires understanding every layer of the stack, and keeping it low requires total team alignment because any one engineer can degrade it with an aberrantly slow test. They also used LLMs to surface many optimization opportunities (inspired by Boris Cherny's reported use of Fable for CI-time reduction). All changes fall into four themes:

## 1. Parallelism — keeps time flat as test count rises

- **Initialize the app once, freeze it, then fork** to match the number of available vCPUs in the runner pool (moved from xdist to native forking).
- Unit tests are distributed across runners using **execution-time metrics from previous runs**; within a runner, tests are spread across processes with the **Longest Processing Time (LPT) first** heuristic. Tests without time metrics are deterministically spread via **hash partitioning**.
- Every check runs as a **separate CI job**; jobs on the critical path are made parallel whenever they don't have to be sequential.

## 2. Caching — persistent storage volume per runner pool

A storage volume attached to test runners persists data across executions, saving both repeated computation and network requests:

- A **git mirror of the app code lives on disk**, so each run only does a shallow fetch from GitHub instead of a full checkout.
- **Docker images live on disk** (a job bakes new images as needed); Docker is restarted with the entire data-root coming from the volume, and the disk is **warmed by reading the images and source code** so subsequent reads hit loaded pages.
- A **snapshot of the development database lives in S3**; pulling it avoids DDL to construct the schema and cuts fixture-loading time. Migrations are applied on top only when the PR contains them.

## 3. Hardware — runner startup is CI time too

- They use [Blacksmith](https://www.blacksmith.sh/) for fast runners. Most jobs run on **16 vCPU Ubuntu x64 runners that start within 8–12 seconds** of a code push.
- Profiling startup across machine sizes found **two 16 vCPU machines start faster than one 32 vCPU machine**.

Note the measurement scope when comparing runner claims: Moab's 8–12 s is their own end-to-end figure (code push → job running). Vendor-published numbers measure different slices — Blacksmith states its Firecracker microVMs **boot in under 3 seconds**, which excludes GitHub's own runner registration, while Depot documents **10–45 s from job request to job start** (~15 s of that is AWS provisioning). A neutral 2026 five-vendor shootout explicitly refuses to rank these because "they are not comparable" ([cicdpipelinecost.com](https://cicdpipelinecost.com/depot-vs-namespace-vs-blacksmith)). Self-hosted runners can get startup even lower: [Cirrus Runners](https://cirrus-runners.app/blog/2024/04/11/optimizing-startup-time-of-cirrus-runners/) eliminated the prepare-instance step entirely, bringing VM SSH start to a little over one second.

## 4. Elimination — every abstraction must pay its weight

- Lazy imports (don't import the whole application up front); garbage collection skipped where possible (e.g., during initial app import).
- Skip actions unaffected by the change: DB migration step skipped for PRs with no schema changes; **Semgrep runs only on diffs**, not the whole codebase.
- Fastest tools available replace slower predecessors: **uv, ruff, ty, bun check, oxlint, oxfmt**.
- Pipeline **reports results before exiting the runner** (cleanup stays out of the critical path); completed jobs are polled rather than using the GitHub API for dependencies.
- Telemetry and pytest extensions disabled during the run; Pydantic model compilation deferred until first use; Flask route building deferred.
- FactoryBoy fixtures **persist with a flush instead of a commit**; migrations squashed.

## The deliberate anti-optimization

They intentionally **did not** predict which unit tests are in scope based on PR changes — every single unit test always runs. As the financial source of truth for their customers, they judged the speed boost from scoping not worth the risk. A useful contrast with selection-based approaches such as [FastCI's runtime-evidence test selection](../../../how-to/developertoolspractices/ciperformance/howto-fastci-gpu-intensive-ci-llm-training.md).

## Why it matters for agent-driven development

Most Moab engineers juggle tens of project threads, and CI is the bottleneck on closing each one — fast CI directly shortens the iteration loop for agents. Compare with [keeping CI fast under agent-driven development (Linear's rework)](../../../how-to/developertoolspractices/ciperformance/howto-keep-ci-fast-under-agent-driven-development.md) and the economics of [deciding how many CI shards pay off](../../../how-to/developertoolspractices/ciperformance/howto-decide-github-actions-test-sharding-count.md).

![Subminute CI pipeline diagram](explanation-subminute-ci-monorepo-case-study.svg)

## References

- [Subminute CI — Moab Engineering Blog](https://engineering.moab.com/posts/subminute-ci/)
- [Blacksmith (fast CI runners)](https://www.blacksmith.sh/)
- [Longest Processing Time first scheduling (Wikipedia)](https://en.wikipedia.org/wiki/Longest-processing-time-first_scheduling)
- [Depot vs Namespace vs Blacksmith 2026: Runner Shootout (startup figures, pricing; updated 2026-11-14)](https://cicdpipelinecost.com/depot-vs-namespace-vs-blacksmith)
- [Optimizing startup time of Cirrus Runners](https://cirrus-runners.app/blog/2024/04/11/optimizing-startup-time-of-cirrus-runners/)

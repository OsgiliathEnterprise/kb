---
title: Qdrant Local BM25 Failed with Parallel Workers Because Local Mode Was Not Forwarded
diataxis: Explanation
domain: AI-LLM
topic: vector-databases
source: DEV.to Tech News
source_url: https://dev.to/arbazk07/why-multiprocessing-workers-skipped-local-bm25-inference-in-qdrants-python-client-4ijg
date: '2026-12-30'
keywords:
- knowledge-base
- vector-databases
- AI-LLM
- explanations
---
# Qdrant Local BM25 Failed with Parallel Workers Because Local Mode Was Not Forwarded

Qdrant's Python client handles `Qdrant/bm25` documents differently for remote and local backends. A remote server can perform BM25 inference in Rust, while local mode (`:memory:` or `path=...`) must use client-side FastEmbed inference to produce numeric sparse vectors.

![Qdrant local BM25 multiprocessing failure](qdrant-local-bm25-multiprocessing.svg)

## Root cause

In the sequential path, `ModelEmbedder` knew whether it was in local mode. The parallel path called `pool.ordered_map(...)` without passing `is_local_mode` to each worker. Worker entry points therefore used the default `is_local_mode=False`, assumed a remote server would embed the document, and returned raw `models.Document` objects to `QdrantLocal`, which expected numeric vectors.

The fix in [qdrant-client PR #1863](https://github.com/qdrant/qdrant-client/pull/1863), merged into `dev` on 2026-12-24, forwards the parent's state:

```python
for batch in pool.ordered_map(
    raw_models_batches,
    batch_size=multiprocessing_batch_size,
    is_local_mode=not self._is_builtin_embedder_available,
):
    yield from batch
```

This preserves remote server-side BM25 while enabling local FastEmbed workers. The PR adds a regression test in `tests/embed_tests/test_local_inference.py`; the article describes coverage of `upload_points` and `upload_collection` with `parallel=2` across Python 3.11–3.14.

## Operational implication

A fix merged into `dev` is not proof that every released client contains it. Check the installed package version and commit before relying on the fix. When wrapping instance methods in process pools, audit default arguments on static worker targets: process boundaries do not implicitly inherit mutable parent instance state.

## Verification and release caveat

The source article and PR #1863 distinguish remote and local inference: remote Qdrant server v1.15.2+ can tokenize/score `Qdrant/bm25` natively in Rust, while `QdrantClient(":memory:")` and `path=...` require client-side FastEmbed sparse vectors. The PR was merged by `joein` into `dev` on 2026-12-24 and adds `tests/embed_tests/test_local_inference.py`; its described CI coverage includes `upload_points` and `upload_collection` with `parallel=2` on Python 3.11–3.14. The PR page is not a substitute for checking the CI results and the version actually installed in your environment.

## References

- [Original article and reproduction](https://dev.to/arbazk07/why-multiprocessing-workers-skipped-local-bm25-inference-in-qdrants-python-client-4ijg)
- [qdrant-client PR #1863](https://github.com/qdrant/qdrant-client/pull/1863)
- [Original author's write-up](https://arbazk07.github.io/posts/qdrant-local-bm25-multiprocessing/)

---
title: Why Delegating Temp Directory Cleanup to Python's GC Is an Anti-Pattern
diataxis: Explanation
domain: programming
topic: python
source: DEV.to Tech News
source_url: https://dev.to/flude_team/the-leak-that-wont-die-how-we-broke-pythons-tempfile-95o
date: 2026-09-15
keywords:
- knowledge-base
- python
- programming
- explanations
---
# Why Delegating Temp Directory Cleanup to Python's GC Is an Anti-Pattern

A production post-mortem from the Flude team (C++ SDK with a Python engine) documents how "trusting the GC" for `tempfile` cleanup caused repeated CI failures: `/tmp` filling with thousands of orphaned directories, then — after the "fix" — multi-minute synchronous disk deletions blocking the main thread. The lesson: **finalizers are the wrong owner for heavy system resources**.

## The Failure Sequence

### Stage 1: Explicit cleanup that never runs

The engine ran Doxygen per module: `tempfile.mkdtemp()` → write a dynamic `Doxyfile` → parse hundreds of MB of XML → `cleanup()` with `shutil.rmtree()`. The flaw: if parsing raised, the pipeline aborted before `cleanup()` executed, leaving megabytes of garbage in `/tmp` forever. Nightly CI builds eventually died with `No space left on device`, and `/tmp` was full of directories prefixed `ude_xml_`.

A `try/finally` wrapper wasn't viable because the engine's logic was smeared across dozens of classes — the creation site and cleanup site couldn't be colocated.

### Stage 2: "Fix" via finalizers (the trap)

The rewrite switched to `tempfile.TemporaryDirectory`, whose `__del__` finalizer deletes the folder when the object is garbage-collected, and kept references in a global list on the manager class:

```python
temp_dir_obj = tempfile.TemporaryDirectory(prefix="ude_xml_")
self._active_temp_dirs.append(temp_dir_obj)  # keeps it alive until script end
```

This looked elegant — "the folder lives exactly as long as the engine needs it" — and complaints stopped for a few days. Then CI crashed again, worse than before.

### Stage 3: Why the GC made it worse

Three compounding problems:

1. **Delayed collection.** The engine parsed dozens of modules sequentially, creating one directory per module. Circular references in the parsers (AST nodes referencing parents, classes holding child lists) meant objects weren't reclaimed immediately — they waited for a full GC cycle. `TemporaryDirectory` objects piled up in RAM by the hundreds, and with them their on-disk directories.
2. **Uncontrollable timing.** You cannot control *when* the GC runs, so you cannot control when the disk I/O happens.
3. **Synchronous deletion storm.** When the GC finally collected the batch, each finalizer triggered a massive synchronous file deletion on the main thread — blocking execution for minutes and causing timeouts in other services on the same server.

## The Real Fix: Deterministic Lifecycle via Context Managers

The rewrite enforced one rule: **creating the folder and cleaning it up must happen in the same place.** All access to the temp files happens inside a `with` block, so cleanup is attempted at block exit — even when an exception propagates:

```python
with tempfile.TemporaryDirectory(prefix="ude_xml_") as tmpdir:
    write_doxyfile(tmpdir)
    xml = run_doxygen(tmpdir)      # if this raises...
    parse(xml)                     # ...cleanup is still attempted on exit
# cleanup is attempted here; handle any cleanup error, no GC involved
```

Two supporting measures:

- **Janitor sweep.** Before each build starts, a janitor scans `/tmp` for orphaned `ude_xml_*` directories and force-cleans them with a warning log — defense in depth against any future regression.
- **Colocation discipline.** The architectural change that actually mattered was moving the temp directory's lifecycle to one code site so create/cleanup can't be separated by an exception path.

## Generalizable Principles

1. **Finalizers are for best-effort hints, not correctness-critical resources.** `__del__` timing is non-deterministic (circular references, GC generation thresholds, interpreter shutdown order). Anything whose cleanup has a cost — disk I/O, network calls, locks — must have a deterministic owner.
2. **Batched finalizer execution creates load spikes.** N deferred cleanups become one synchronous burst on the main thread. If you must defer work, do it in a background worker with bounded concurrency, not in `__del__`.
3. **`with` blocks make exception paths free.** The context manager's `__exit__` runs on both normal and exceptional exits — this is exactly what `try/finally` gives you without the boilerplate, and it works even when the resource spans multiple classes (pass the directory path down; only the owner holds the handle).
4. **Add a janitor for anything that can leak.** Orphaned artifacts from crashed runs are inevitable in long-lived CI runners; a pre-run sweep converts "disk full" into a logged warning.

## Current API Caveats (verified 2026-12-27)

- `TemporaryDirectory` can clean up on context exit, explicit `cleanup()`, object destruction, or interpreter shutdown. Context exit and explicit `cleanup()` provide deterministic timing for cleanup attempts; destruction and shutdown can surface cleanup errors at unpredictable times.
- `ignore_cleanup_errors=True` (Python 3.10+) makes explicit or implicit cleanup best-effort and suppresses otherwise unhandled errors. It can leave artifacts and hide failures, so it is not a substitute for deterministic cleanup.
- `delete=False` (Python 3.12+) disables cleanup on context exit for debugging or conditional cleanup. It does not make finalization deterministic.
- Do not modify the directory tree concurrently with cleanup. The documentation warns that cleanup is not robust against tree modification; on platforms without attack-resistant `shutil.rmtree`, symlink manipulation during cleanup can also be unsafe.
- A hard process kill can bypass context exit entirely, so the janitor sweep remains useful defense in depth.

## References

- [The Leak That Won't Die: How We Broke Python's tempfile — DEV.to](https://dev.to/flude_team/the-leak-that-wont-die-how-we-broke-pythons-tempfile-95o)
- [Python docs: tempfile — Temporary files and directories](https://docs.python.org/3/library/tempfile.html)
- [Python 3.12 docs: `TemporaryDirectory`](https://docs.python.org/3.12/library/tempfile.html#tempfile.TemporaryDirectory)
- [Python 3.12 docs: `shutil.rmtree`](https://docs.python.org/3.12/library/shutil.html#shutil.rmtree)

## Further Reading

- [PEP 442 — Safe object finalization](https://peps.python.org/pep-0442/) — since Python 3.4, `__del__` is *safe* to define even with reference cycles, but timing remains non-deterministic: safety ≠ determinism, which is exactly the trap the Flude engine hit.
- [bpo-19077 — More robust TemporaryDirectory cleanup](https://bugs.python.org/issue19077) — the CPython thread that hardened `TemporaryDirectory.__exit__`. `ignore_cleanup_errors` was added to `TemporaryDirectory` in Python 3.10 and `delete` in 3.12; the `onexc`/`onerror` callbacks belong to `shutil.rmtree` (`onexc` was added and `onerror` deprecated in 3.12), not to `TemporaryDirectory`. Cleanup robustness was added *around the context manager*, not the finalizer — confirming where CPython considers the ownership boundary.
- [cpython#85034 — TemporaryDirectory context manager can fail to propagate exceptions generated within its context](https://github.com/python/cpython/issues/85034) — cleanup failures can mask the original exception; the issue reports a fix for Python 3.8/3.9. This is an exception-propagation issue, not a general failure to remove the directory.
- [Right way to clean up a temporary folder in a Python class (Stack Overflow)](https://stackoverflow.com/questions/13379742/right-way-to-clean-up-a-temporary-folder-in-python-class) — the accepted answer prefers explicit `try/finally` or a context manager and notes that a hard process kill can still bypass cleanup.

## Related

- [[explanation-python-str-lower-idna-unicode-cve-2026-17084]]

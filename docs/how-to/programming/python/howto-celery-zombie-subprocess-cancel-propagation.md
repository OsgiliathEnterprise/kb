---
title: 'Stopping Zombie Subprocesses in Celery: Signal-Safe Cancellation Propagation'
diataxis: How-to Guide
domain: programming
topic: python
source: DEV.to Tech News
source_url: https://dev.to/toai/stopping-zombie-subprocesses-in-celery-signal-safe-cancellation-propagation-for-task-timeouts-1j73
date: 2026-12-18
keywords:
- knowledge-base
- python
- programming
- how-to
---
# Stopping Zombie Subprocesses in Celery: Signal-Safe Cancellation Propagation

## The Failure Mode

Celery's built-in timeouts only kill the **task process**, not the child processes it spawned. When a Celery worker running `subprocess.Popen` trees is terminated (timeout, warm shutdown `SIGTERM`, orchestration kill), the children are **reparented to PID 1** and keep running detached — silently consuming CPU, I/O, database connections, and locks until the pool exhausts and cascades into an outage.

Why the built-ins are not enough:

- `soft_time_limit` raises `SoftTimeLimitExceeded` **inside** the task — it does nothing to already-spawned OS children.
- `time_limit` forcefully terminates and **replaces the worker child process** — again, arbitrary `Popen` trees fall through.
- Celery 5.2+ on Linux uses `prctl(2)` with `PR_SET_PDEATHSIG` so the kernel signals children when the parent worker dies abruptly, but this does not cover warm `SIGTERM` shutdowns, custom application-level timeout windows, or children that need a grace period to close external resources.

The fix is a **cancellation propagation layer**: a worker wrapper that installs a `SIGTERM` handler, forwards termination to every supervised child, and escalates `SIGTERM` → `SIGKILL` after a bounded grace period.

## Step 1 — Validate the task payload (Pydantic contract)

Never let unvalidated command strings reach the process-spawning layer. Use `List[str]` with `shell=False` and enforce a positive timeout:

```python
from pydantic import BaseModel, Field
from typing import List, Optional

class TaskPayload(BaseModel):
    task_id: str = Field(..., description="Unique identifier for the task")
    command: List[str] = Field(..., description="Argument list (used with shell=False)")
    timeout_seconds: float = Field(..., gt=0, description="Task timeout duration in seconds")

class TaskResult(BaseModel):
    task_id: str
    status: str
    exit_code: Optional[int] = None
    stdout: Optional[str] = None
    stderr: Optional[str] = None
    error_message: Optional[str] = None
```

## Step 2 — Install a signal handler on the main thread only

Under CPython's `signal` module rules, **only the main thread of the main interpreter may call `signal.signal()`** — from any background thread it raises `ValueError`. Guard registration explicitly and restore the original handler afterwards so worker state stays clean:

```python
import signal, threading

class CeleryCancelPropagationWorker:
    def __init__(self, payload: TaskPayload):
        self.payload = payload
        self.process = None
        self._is_cancelled = False
        self._lock = threading.Lock()

    def _handle_sigterm(self, signum, frame):
        with self._lock:
            self._is_cancelled = True
        if self.process and self.process.poll() is None:
            try:
                self.process.terminate()
            except ProcessLookupError:
                pass

    def execute(self) -> TaskResult:
        is_main_thread = threading.current_thread() is threading.main_thread()
        original_sigterm = None
        if is_main_thread:
            try:
                original_sigterm = signal.signal(signal.SIGTERM, self._handle_sigterm)
            except ValueError:
                is_main_thread = False
        # ... spawn, poll, teardown (see Step 3) ...
```

Both the handler and the polling loop mutate `_is_cancelled` **under the same lock**, so a `SIGTERM` arriving exactly as the process finishes is reported as `CANCELLED_OR_TIMEOUT` instead of being misclassified as a normal failure.

## Step 3 — Poll, escalate SIGTERM → SIGKILL, drain pipes

```python
start_time = time.time()
timed_out = False
while True:
    if self.process.poll() is not None:
        break
    if time.time() - start_time > self.payload.timeout_seconds:
        timed_out = True
        with self._lock:
            self._is_cancelled = True
        if self.process.poll() is None:
            try:
                self.process.terminate()          # SIGTERM
                self.process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self.process.kill()               # SIGKILL fallback
                self.process.wait()               # reap the entry
        break
    time.sleep(0.1)

try:
    stdout_str, stderr_str = self.process.communicate(timeout=2)
except subprocess.TimeoutExpired:
    self.process.kill()
    stdout_str, stderr_str = self.process.communicate()
```

Key mechanics:

1. **Escalation path**: `terminate()` + `wait(timeout=3)`, then `kill()` + `wait()` if the child ignores `SIGTERM` or hangs in uninterruptible cleanup — guarantees runaway scripts are terminated **and reaped**, never lingering in the process table.
2. **Pipe draining without deadlocks**: `communicate(timeout=2)` after the polling loop flushes stdout/stderr and closes fds, with one final `kill()` guard for descendants holding the pipe open and delaying EOF.
3. **Deterministic exit codes**: return `130` on `CANCELLED_OR_TIMEOUT` (external cancellation) vs `1` on `FAILED` — orchestration can distinguish them. Serialize structured results with `orjson` + Pydantic v2 `model_dump()`.

## Production Results Reported

After deploying this wrapper under load testing: managed children caught `SIGTERM`, ran shutdown hooks, and closed DB connections before exiting — **connection pool exhaustion disappeared completely**; the `SIGKILL` escalation acted as the safety net for infinite-loop scripts.

## Gotchas

- Registering the handler off the main thread raises `ValueError` — in prefork workers the task runs in the child's main thread, so this works, but in threaded/embedded contexts fall back to polling-only cancellation.
- Always restore the original `SIGTERM` handler in a `finally`-style path; leaking your handler into the next task corrupts worker state.
- `PR_SET_PDEATHSIG` (Celery 5.2+) covers hard parent death only — it is complementary, not a substitute, for explicit propagation during warm shutdowns.
- Verify timeout semantics against the official docs: the Workers Guide defines `--time-limit` as "the maximum number of seconds a task may run before the process executing it is terminated and replaced by a new process".

## References

- Original article: [Stopping Zombie Subprocesses in Celery (DEV.to)](https://dev.to/toai/stopping-zombie-subprocesses-in-celery-signal-safe-cancellation-propagation-for-task-timeouts-1j73)
- Celery Workers Guide (time limits, warm/cold shutdown): [Celery Workers Guide](https://docs.celeryq.dev/en/stable/userguide/workers.html)
- Related note: Domain events vs exceptions and Celery tradeoffs

---
title: Enforce a workflow-wide execution budget and agent kill switch
diataxis: How-to Guide
domain: developer-tools-practices
topic: ai-coding-agents
source: TheNewStack
source_url: https://thenewstack.io/ai-agent-kill-switch/
date: '2026-12-22'
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- how-to
---
# Enforce a workflow-wide execution budget and agent kill switch

A retry loop can look correct in isolation while the orchestrator bypasses its stopping conditions by creating a fresh execution budget for every invocation. The fix is an execution contract: classify failures, consume a shared budget before every tool call, retry only explicitly transient errors, and return an explicit orchestrator outcome.

## 1. Define failure semantics first

| Failure | Required behavior |
| --- | --- |
| Temporary service timeout | Retry only within the remaining attempts and budget |
| Permission denied | Block immediately; never retry |
| Execution budget exhausted | Stop and escalate for human review |
| Unexpected application error | Record and fail; do not blindly retry |

Use distinct exception types so a programming defect cannot masquerade as a temporary infrastructure failure.

## 2. Implement the shared budget and bounded retry loop

Create one `ExecutionBudget` at the workflow boundary and pass the same instance through every invocation. The following example is the implementation exercised during this research pass.

```python
from dataclasses import dataclass
from typing import Callable, TypeVar

T = TypeVar("T")


class TransientToolError(Exception):
    pass


class AuthorizationDenied(Exception):
    pass


class BudgetExceeded(Exception):
    pass


@dataclass
class ExecutionBudget:
    max_calls: int
    calls: int = 0

    def consume(self) -> None:
        if self.calls >= self.max_calls:
            raise BudgetExceeded("Tool-call budget exhausted")
        self.calls += 1


def execute_tool(
    tool: Callable[[], T], budget: ExecutionBudget, max_attempts: int = 3
) -> T:
    if max_attempts < 1:
        raise ValueError("max_attempts must be positive")
    for attempt in range(1, max_attempts + 1):
        budget.consume()
        try:
            return tool()
        except AuthorizationDenied:
            raise
        except TransientToolError:
            if attempt == max_attempts:
                raise
    raise RuntimeError("unreachable")


def run_workflow(tool: Callable[[], T], budget: ExecutionBudget) -> str:
    try:
        execute_tool(tool, budget)
        return "completed"
    except AuthorizationDenied:
        return "blocked"
    except BudgetExceeded:
        return "escalated"
    except TransientToolError:
        return "escalated"
    except Exception:
        return "failed"
```

`max_attempts=3` means three total calls, not an initial call plus three retries. The budget is checked before each call, and a permission denial never enters the retry path.

## 3. Test the stopping conditions

Save the implementation as `agent_kill_switch.py` and use the following test suite as `test_agent_kill_switch.py`:

```python
import unittest
from unittest.mock import Mock

from agent_kill_switch import (
    AuthorizationDenied,
    ExecutionBudget,
    TransientToolError,
    run_workflow,
)


class KillSwitchTests(unittest.TestCase):
    def test_permission_denial_never_retries(self):
        tool = Mock(side_effect=AuthorizationDenied("Forbidden"))
        budget = ExecutionBudget(max_calls=5)
        result = run_workflow(tool, budget)
        self.assertEqual(result, "blocked")
        self.assertEqual(tool.call_count, 1)

    def test_budget_survives_invocations(self):
        tool = Mock(side_effect=TransientToolError("Timeout"))
        budget = ExecutionBudget(max_calls=4)
        self.assertEqual(run_workflow(tool, budget), "escalated")
        self.assertEqual(run_workflow(tool, budget), "escalated")
        self.assertEqual(tool.call_count, 4)
        self.assertEqual(budget.calls, 4)

    def test_transient_failure_can_recover(self):
        tool = Mock(side_effect=[TransientToolError("Timeout"), "OK"])
        budget = ExecutionBudget(max_calls=3)
        self.assertEqual(run_workflow(tool, budget), "completed")
        self.assertEqual(tool.call_count, 2)


if __name__ == "__main__":
    unittest.main()
```

Run:

```bash
python3 -m unittest -v test_agent_kill_switch.py
```

The three tests were executed successfully during this research pass. The budget test is the important regression test: two workflow invocations share four calls in total, and the second invocation escalates instead of receiving a fresh budget.

## 4. Make the production limits durable

- Persist budget state if a process can restart; an in-memory counter does not survive a restart.
- Use atomic shared storage for concurrent or distributed workers.
- Add bounded exponential backoff, jitter, an overall deadline, and idempotency keys for state-changing operations.
- Track independent ceilings for model requests, tokens, elapsed time, and monetary cost where needed.
- Enforce the ceiling in the trusted orchestration layer, not in a system prompt asking the model to stop.

![Diagram 1 — howto-agent-retry-budget-kill-switch](howto-agent-retry-budget-kill-switch-excalidraw-1.svg)

## References

- [RSS article: The kill switch that AI forgot](https://thenewstack.io/ai-agent-kill-switch/)
- [Python dataclasses documentation](https://docs.python.org/3/library/dataclasses.html)
- [Python unittest.mock documentation](https://docs.python.org/3/library/unittest.mock.html)

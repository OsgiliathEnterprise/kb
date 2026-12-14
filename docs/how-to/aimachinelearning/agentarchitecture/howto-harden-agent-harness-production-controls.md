---
title: 'Harden an Agent Harness: Production Controls Before Model Upgrades'
diataxis: How-to Guide
domain: ai-machine-learning
topic: agent-architecture
source: DZone AI/ML
source_url: https://dzone.com/articles/ai-agents-failing-in-production
date: 2026-12-14
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- how-to
---
# Harden an Agent Harness: Production Controls Before Model Upgrades

When an agent fails in production, teams upgrade the model first — usually the wrong place to start. The **harness** (everything the system does around the model: what it sees, what it can call, how work is checked, when it stops) decides whether failures get caught, contained, and recovered from. Note this complements the Freehand "bitter lesson" finding (less harness = better for frontier models): strip *prescriptive* harness logic, but keep — and enforce in code — the *control* mechanisms below.

## The harness component table

| Component | Responsibility | Failure when absent |
|---|---|---|
| Agent loop | plan-act-observe cycles; stopping conditions | infinite loops or premature exit |
| Tool layer | capabilities behind defined schemas | wrong tool selected; malformed results |
| Context manager | selects what the model sees each turn | overloaded context; ignored instructions |
| Verification | deterministic checks on the work | confident-but-incorrect output ships |
| Budget controls | step, token, time limits | runaway cost; stuck runs |

## Procedure

1. **Shrink the tool set.** Every tool description eats context and adds a choice; overlapping tools (two codebase searches with slightly different scopes) multiply malformed calls. Start small and tightly scoped; measure selection accuracy, task success, latency, token cost. Keep a rarely used tool only if a high-value task needs it; otherwise load on demand.
2. **Never let tools fail silently.** An empty result / `None` on error becomes "real evidence" and the agent reasons from a false premise. Return the **same result shape** for success, test failure, timeout, and execution error:
   ```python
   def run_tests(path: str) -> dict:
       """Run pytest and preserve enough information for the next decision."""
       try:
           result = subprocess.run(["pytest", path, "--tb=short"],
                                   capture_output=True, text=True, timeout=60)
           return {"status": "passed" if result.returncode == 0 else "failed",
                   "passed": result.returncode == 0,
                   "returncode": result.returncode,
                   "output": result.stdout[-3000:],
                   "errors": result.stderr[-1000:] if result.stderr else None}
       except subprocess.TimeoutExpired:
           return {"status": "timeout", "passed": False, "returncode": None,
                   "output": "", "errors": "Tests timed out after 60s. Try a specific test file."}
       except OSError as exc:
           return {"status": "error", "passed": False, "returncode": None,
                   "output": "", "errors": f"Could not run pytest for '{path}': {exc}"}
   ```
   Error messages should say **what to try next** alongside what failed; trim output to what matters for the next decision (full logs are mostly noise).
3. **Scope context to the task** instead of dumping it in wholesale.
4. **Verify externally before "done".** Require deterministic signals (tests, schema checks, evaluator) to pass; don't accept the model's own claim of completion.
5. **Enforce budgets in code, not prompts.** "Stop after 20 steps" in a prompt is a suggestion; `range(max_steps)` is a guarantee. Catch repeated identical tool calls, make retries idempotent where possible, and stop/escalate on loops, cost-limit breach, or approaching externally-visible side effects.
6. **Observe and contain production runs.** Record tool errors, retries, latency, token cost, verification results, and *why each run stopped*. For state-mutating tools: authentication, least-privilege permissions, sandboxing, rate limits, idempotency; human approval for destructive or high-impact actions.
7. **Write down codebase conventions where the agent can read them.**

## Debugging order when an agent fails

Tool outputs → context contents → verification signals → budgets → permissions → external dependencies — *then* model, task definition, data, or evaluator. Also: a good harness can't cancel out model quality, vague tasks, bad data, missing permissions, or flaky external systems — it bounds the damage, not the competence.

## References

- Original article: [Why AI Agents Fail in Production: Fix the Harness Before Upgrading the Model](https://dzone.com/articles/ai-agents-failing-in-production)
- Related notes in this vault: explanation-freehand-bitter-lesson-agent-harnesses (ai-machine-learning/agent-architecture), explanation-tool-descriptions-are-the-contract (developer-tools-practices/mcp)

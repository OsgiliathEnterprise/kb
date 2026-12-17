---
title: Checkpoint-Bound Evidence for Long Coding-Agent Tasks — Rejecting Stale Test
  Reports Across Interruptions and Compaction
diataxis: How-to Guide
domain: software-engineering
topic: ai-assisted-dev
source: DEV.to Tech News
source_url: https://dev.to/nnennandukwe/do-coding-agents-keep-following-skills-during-long-tasks-1l38
date: 2026-12-17
keywords:
- knowledge-base
- ai-assisted-dev
- software-engineering
- how-to
---
# Checkpoint-Bound Evidence for Long Coding-Agent Tasks

*A coding task can outgrow the conversation that started it. The agent reads requirements, investigates failures, edits files, runs tests, resumes after an interruption — and somewhere in that sequence an earlier instruction stops shaping its next action. Loading a skill once doesn't prove the agent still follows it, especially because the client may compact older context: the model's later "transcript" is not the transcript you have.*

## Step 1 — Define "following the skill" as an observable requirement

Not "the agent seems to remember." Pick a requirement with visible consequences, e.g. a verification skill that says: **before requesting review, run the required tests against the current candidate and provide evidence identifying that candidate.** Two parts: (a) the check was performed, (b) the result applies to the *version being handed over*. "Tests passed" in prose satisfies neither. The [Agent Skills client guide](https://agentskills.io/client-implementation/adding-skills-support) covers preserving skill instructions through context compaction — how a client retains or reloads instructions is implementation-specific, so **file loading, later behavior, and client context handling are three separate things to investigate**.

## Step 2 — Persist a task record outside the conversation

Save a short record: requested outcome, active skill revision, **candidate identifier**, test command and result, unresolved issues. Link to the actual output rather than replacing it with a confident summary.

The stale-evidence bug: a helper is tested, then edited after a session restart — the old report still says `passed: true`. The missing question is *which source bytes that result covered*. For a teaching example, a hash identifies the bytes; a real delivery system should bind evidence to the full relevant input set: source, tests, dependencies, configuration, generated artifacts. Keep the record narrow enough to inspect — a handoff that repeats the whole transcript makes the next required action harder to find.

## Step 3 — Make the checkpoint reject stale evidence

The article's demonstration (re-run locally with python3 on 2026-12-17; output: `current: accepted; stale and malformed: rejected`):

```python
from hashlib import sha256

def digest(source: bytes) -> str:
    return sha256(source).hexdigest()

def ready(source: bytes, report: dict) -> bool:
    return (
        report.get("candidate_sha256") == digest(source)
        and report.get("passed") is True
    )

original = b"return now >= expiry\n"
changed = b"return now > expiry\n"
report = {"candidate_sha256": digest(original), "passed": True}

assert ready(original, report)                      # current: accepted
assert not ready(changed, report)                    # code edited after the run
assert not ready(original, {})                       # missing evidence
assert not ready(original, {**report, "passed": "true"})  # string, not bool
```

This is only the **comparison logic**. In a real workflow the report must come from the **test harness**, not from the agent — accepting an agent-authored hash and success claim without checking their origin leaves the central problem unresolved (same trust boundary as [AudIT winner/critic disagreement audits](../../../explanations/softwareengineering/aiassisteddev/explanation-auditing-winner-critic-disagreement-silent-failures.md)).

## Step 4 — Test an agent across a long task

1. Choose **one** instruction with visible consequences (e.g. rerun tests after a source edit).
2. Run A (control): short task. Run B: same task with realistic intermediate work plus a **documented interruption or an actual client compaction event**.
3. Give both runs the same later change; inspect what happens before handoff. Did the agent reload the skill if needed? Rerun the check? Attach evidence for the updated candidate?
4. **Record the actual event.** Pasting a handmade summary into a new chat tests summary-based handoff — it does *not* prove how the client's own compaction behaves. Label those experiments separately.
5. Fix the variables: same client, model, skill revision, repository snapshot. (A single checkpoint demo is not a measured retention study — don't quote it as a general pass rate.)

## Step 5 — Gate handoff, don't remind

Require the evidence **at the point where it is used**: for review, tests tied to the patch under review; for release, a verified artifact plus a required CI decision. Use the skill to explain *how* to produce the evidence and recover after interruption; use an **independent enforced check** where a missed step must block progression. A reminder in prose can't provide the same guarantee.

**Design principle:** build long tasks around recoverable checkpoints. The agent can reread instructions and continue; the *workflow* verifies whether the current result is ready. You never have to infer reliable behavior from how much of the earlier conversation the agent appears to remember.

## Related in this KB

- [GSE: globally reusable skills for coding agents](how-to-gse-globally-reusable-skills-coding-agents.md) — how skills are packaged; this note covers whether they survive.
- [Harness design for coding agents](../../../explanations/aimachinelearning/agentarchitecture/explanation-harness-design-coding-agents.md)
- [Confidence-routed guardrail cascades](../../cloudinfrastructure/llmserving/how-to-confidence-routed-guardrail-cascades.md) — enforced checks vs. prose reminders, at serving time.

## References

- [DEV.to — Do Coding Agents Keep Following Skills During Long Tasks? (Nnenna Ndukwe, 16 Dec 2026)](https://dev.to/nnennandukwe/do-coding-agents-keep-following-skills-during-long-tasks-1l38)
- [Agent Skills — client implementation / adding skills support](https://agentskills.io/client-implementation/adding-skills-support)

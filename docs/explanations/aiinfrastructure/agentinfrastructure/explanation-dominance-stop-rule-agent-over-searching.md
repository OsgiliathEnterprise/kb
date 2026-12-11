---
title: 'The Dominance Stop Rule: Killing Agent Over-Searching at Inference Time (ParetoPush,
  Aldebaran)'
diataxis: Explanation
domain: ai-infrastructure
topic: agent-infrastructure
source: DEV.to Tech News
source_url: https://dev.to/phantom-byte/stop-ai-agents-from-over-searching-inference-time-stopping-cost-control-1287
date: '2026-12-11'
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- explanations
---
# The Dominance Stop Rule: Killing Agent Over-Searching at Inference Time

Researchers tracking confidence in the gold answer along an agent trajectory found a
counter-intuitive shape: confidence **climbs for a few tool calls, peaks, then falls** while
the agent keeps searching. A correct answer already in context gets **diluted by weaker
evidence gathered later** — so the best answer usually arrives *before* the last tool call,
and everything after it costs money while making the output worse. Over-searching is a
**correctness bug before it is a billing problem**.

![Dominance stop rule](diagram-dominance-stop-rule.svg)

This is the finding behind **ParetoPush** (arXiv 2612.14034, Dec 8 2026): accuracy went *up*
while tool calls went *down* across four multi-hop QA benchmarks.

## Why cheap tokens hide the waste

Token consumption rose **89% since late July** while total spend stayed flat, because price
per token fell **47%**. Cheap tokens make waste look small per request — multiply it across
every request, day, and agent. The lever is engineering, not the model: one checkpoint run
through **eight coding harnesses on 230 tasks** (MiniMax Code technical report, arXiv
2612.13801) produced converged top-line scores with **~3x variance in per-task token cost**.

## Getting a confidence score (three options, cheap → strong)

1. **Token logprobs** — commit to a short answer behind a fixed prefix, read the first answer
   token's probability. Cheap, noisy, blind to whether the token was right.
2. **Judge/critic call** — a small model scores the candidate 0–1 against a written rubric.
   Spend the extra call **when the candidate changes**, not on a timer.
3. **Internal state probe** — with open weights, read hidden states at the action decision and
   predict eventual success. No extra calls, but API-only teams lack the access.

Whichever you pick, validate that the score **moves with correctness on your own traffic**
before trusting it as a stopping signal.

## The four-step Dominance Stop Rule (no retraining — harness control)

1. **Snapshot** confidence each time the candidate answer changes.
2. **Test dominance**: the new answer must beat the incumbent by a clear margin to replace it.
3. **Cut off** after N consecutive calls fail to beat the incumbent; return the incumbent.
4. **Keep the ledger**: log every snapshot next to the call that produced it, so you can show
   which call earned its cost.

```python
def stop_point(snaps, margin=0.05, patience=2):
    if not snaps:              # no answer yet: return no stop
        return None
    best, stale = 0, 0
    for i, s in enumerate(snaps[1:], start=1):
        if s > snaps[best] + margin:
            best, stale = i, 0         # new incumbent, reset the count
        else:
            stale += 1
            if stale >= patience:
                return best            # keep the incumbent
    return best

conf = [0.41, 0.68, 0.79, 0.74, 0.70, 0.66]
print(conf[stop_point(conf)])          # 0.79 — the peak, three calls before the end
```

## Match retrieval depth to difficulty too

Stopping on time is half the rule; not spending depth on easy questions is the other half.
**Aldebaran** (arXiv 2612.13965) sets `nprobe` — the number of vector-search partitions read —
**per query**, using a lightweight difficulty reader: recall on difficult queries rose from
**77.5% to 91%**, while end-to-end retrieval latency fell **up to 1.61x** vs the strongest
distributed baseline and **>8x** vs monolithic systems.

## When the stop rule lies (guards)

| Failure mode | Guard |
| --- | --- |
| False early peak (wrong but confident) | Keep one cheap verification call in the budget for high-stakes queries |
| Uncalibrated score | Calibrate on your own labeled set before trusting a margin |
| Guessed cutoff | Set `patience` per query class, from the ledger |

## When NOT to use it

- **Exhaustive coverage work** — security sweeps, e-discovery, due diligence, literature
  reviews are graded on what they *found*, not the single best answer; cutting search short is
  the failure mode there.
- **Verification that must happen last** — a primary-source check after the evidence lands
  changes the answer, and confidence cannot see it coming.
- **Queries your index does not cover** — the model is often confident *and* wrong (the false
  peak above).
- **Anything you wouldn't ship without a human read** — run the rule, keep the ledger, still
  send it to a reviewer.

## The billing context

From **January 2027**, Dynamics 365 agents burn Copilot Credits **by task complexity** instead
of a fixed count per action (70–75 credits for a clean invoice, 150–300 for a messy one). The
work an agent does is moving onto the invoice line; a tool-call ledger and a stop rule are how
that number stays under your control. Procurement is already moving to **cost per correct
answer**, not cost per million tokens — report it that way.

## Related

- [[Typed Plans and Lightweight Judges for Reliable Tool-Calling Agents]](explanation-typed-plans-lightweight-judges-tool-calling.md)
- [OAK-Forge: Measuring and Mitigating Verdict Errors in AI-Infrastructure Agents](../../../how-to/aiinfrastructure/agentinfrastructure/how-to-oak-forge-verdict-error-mitigation.md)

## References

- [DEV.to — Stop AI Agents From Over-Searching: Inference-Time Stopping & Cost Control](https://dev.to/phantom-byte/stop-ai-agents-from-over-searching-inference-time-stopping-cost-control-1287)
- [arXiv 2612.14034 — ParetoPush: search-agent stopping method](https://arxiv.org/abs/2612.14034)
- [arXiv 2612.13965 — Aldebaran: difficulty-adaptive distributed retrieval](https://arxiv.org/abs/2612.13965)
- [arXiv 2612.13801 — MiniMax Code technical report (harness comparison)](https://arxiv.org/abs/2612.13801)

---
title: We wrote down why a bug kept coming back. Agents found it less often.
diataxis: Explanation
domain: software-development
topic: testing
source: DEV.to
source_url: https://dev.to/stark97/we-wrote-down-why-a-bug-kept-coming-back-agents-found-it-less-often-293n
date: '2026-12-29'
keywords:
- knowledge-base
- testing
- software-development
- explanations
---
# We wrote down why a bug kept coming back. Agents found it less often.

A small trial tested whether short fault records help coding agents find files where a recurring bug still exists. The measured result was negative: **with a record, agents hit 8 of 18 fault kinds; without one, they hit 11 of 18**. The authors did not build the proposed feature.

![Fault-notes trial results and predeclared criteria](agent-fault-notes-trial.svg)

## Predeclared hit rule and pass mark

A hit required a named file that already existed when the first two repairs were supplied, was not touched by either of those repairs, and was changed by a repair more than a day later. The rule has a blind spot: a file can contain the fault but score zero if nobody ever repaired it.

The pass mark required the note arm to hit at least **9 of 18** kinds, beat the no-note arm by **3 kinds**, and beat a plain script by **3 kinds**. It was raised once from 8 to 9 about three minutes before the first answer because a stronger script forced the change. The authors say the counting rules were set before any answer was read and the pass mark was fixed before any answer existed.

## Trial setup

The repository had pages for 23 fault kinds, but only 18 could be scored using later repairs as answer keys. Both arms received the first two repairs' diffs and commit messages plus code as it stood at the second repair, without history. The note arm additionally received a record of at most **180 words**, written from those same two repairs, describing the broken rule, why nothing stopped the fault, and how to recognize it elsewhere. Each agent named at most ten candidate files.

Three agents wrote six records each, and three agents per arm answered six kinds each once. A non-model script graded answers and was the best of four script variants selected on the same 18 kinds. Searchers and record writers used `claude-sonnet-5-6` at high effort in Claude Code 2.1.358; the lead agent used `claude-opus-5-6`.

| Arm | Fault kinds hit | Right files |
| --- | ---: | ---: |
| With record | 8 / 18 | 14 / 166 |
| Without record | 11 / 18 | 17 / 154 |
| Script, no model | 6 / 18 | not counted |

The note arm missed all three pass criteria: one kind short of 9, three kinds behind no-note, and only two kinds ahead of the script.

## What the result does—and does not—show

Only four kinds split the two agent arms: three went only to no-note and one gave the note arm three right files versus two without. Seven kinds tied and seven produced no right files in either arm. The authors estimate that a split this uneven would occur about one time in four by chance if notes had no effect, so this trial **does not prove notes hurt** or anchor agents to wrong files.

Other limits matter: each arm ran once per kind; this was one repository; both arms received two known related repairs as a head start, so the trial does not test discovering that relationship; and commit messages were available to both arms. Records were short and model-written, with one writer calling its own record weak. Six kinds shared a conversation within each arm, project instructions loaded in every agent, and three of 36 diffs hit a 60,000-character cutoff.

Token totals also need context: about **408,000** tokens for record writers, **692,000** for no-note, and **774,000** for the note arm. These are summed final conversation sizes, not bills; no price was read, so no monetary saving is claimed. The authors' next step is a separately specified trial comparing one earlier repair with only the agent's own repair, with the pass mark fixed first.

## References

- [DEV.to: We wrote down why a bug kept coming back. Agents found it less often.](https://dev.to/stark97/we-wrote-down-why-a-bug-kept-coming-back-agents-found-it-less-often-293n)
- [Experiment record: ontology-atlas repository](https://github.com/wlsdks/ontology-atlas)

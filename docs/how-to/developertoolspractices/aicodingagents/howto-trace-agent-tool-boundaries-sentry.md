---
title: Trace Agent Tool Boundaries and Move Parsing Out of the Model
diataxis: How-to Guide
domain: developer-tools-practices
topic: ai-coding-agents
source: DEV.to Tech News
source_url: https://dev.to/sierrabit27/how-a-dispatch-agent-borrowed-0945-from-its-own-prompt-54nk
date: 2026-12-28
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- how-to
---
# Keep structured values out of the model's control

A dispatch-agent experiment shows why a worked example in a prompt can leak into tool arguments. The prompt contained a P03 example with a 09:45 deadline; when the actual P08 request said “diez y media de la mañana” (10:30), the model sometimes copied 09:45 into `cotizar(P08, 4, 09:45)` instead of parsing the requested time.

Changing only the example time changed outputs, and removing it produced other wrong values such as 20:00. The fix was to give the clock to a rule-based reader and let the model only allow or veto the preview.

## Trace the boundary

Record three kinds of spans:

- `gen_ai.invoke_agent` for the overall decision, including decisions that skip inference;
- `gen_ai.chat` for model name, input, output, and token usage;
- `gen_ai.execute_tool` for each reader, route check, or clarification step.

Add independent labels such as `vuelta.route:ok` and `vuelta.extraction:wrong` so extraction failures can be filtered separately from route failures. The source uses a local recorder and a separate uploader with validated Sentry transaction envelopes; no SDK runs inside the model process.

![Rule-based extraction gives the tool a deterministic clock](howto-trace-agent-tool-boundaries-sentry.svg)

## Evaluate the fix

The source reports that the revised reader was exact on 31 of 40 orders and triggered clarification on 37 of 40 ambiguous notes, with three slips. On a separate 80-note holdout, removing the last 19 model calls saved 2,068 tokens and reduced total agent time from 7.75 to 1.53 seconds while preserving all 80 decisions and route outcomes. One wrong proposal still passed because “loaded at the origin” was interpreted as the delivery deadline.

These are synthetic, deliberately difficult notes, not an estimate of field accuracy. Use rotating variants, holdout data, and independent route labels when evaluating similar agent systems.

## References

- [Original experiment and measurements](https://dev.to/sierrabit27/how-a-dispatch-agent-borrowed-0945-from-its-own-prompt-54nk)
- [Sentry agent-tracing instrumentation](https://docs.sentry.io/platforms/javascript/guides/node/agent-tracing/manual-instrumentation/)
- [Sentry transaction envelopes](https://develop.sentry.dev/sdk/foundations/envelopes/)
- [Measurement CSV linked by the author](https://sierrabit27-the-0945-trap.xordan.chatgpt.site/bench.csv)

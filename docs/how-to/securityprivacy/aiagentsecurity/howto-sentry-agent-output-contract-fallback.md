---
title: Constrain unattended agent reports with an output contract and deterministic
  fallback
diataxis: How-to Guide
domain: security-privacy
topic: ai-agent-security
source: DEV.to Tech News
source_url: https://dev.to/fangyinchengit/my-night-shift-agent-lied-about-finishing-sentry-traces-showed-me-exactly-where-3llb
date: '2026-12-27'
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- how-to
---
# Constrain unattended agent reports with an output contract and deterministic fallback

For an unattended agent patrol, do not let a reviewer model turn repository findings into an unsupported morning report. Reduce the prompt, require evidence in the output, and serve a deterministic fallback when the contract fails.

## 1. Instrument the patrol with Sentry

```javascript
Sentry.init({
  dsn: process.env.SENTRY_DSN,
  tracesSampleRate: 1.0,
  sendDefaultPii: false,
});
```

Use environment variables for the DSN and a synthetic fixture for the experiment. Record one `gen_ai.invoke_agent` span per patrol round and child spans for inspector tools and reviewer model calls. Useful custom attributes include:

- `experiment.variant`, `drift.count`, `fallback.used`, and `output.valid`
- `gen_ai.request.model`, input/output token counts, and model latency
- Per-tool latency for `inspect_project` and `summarize_findings`

Sentry uses head-based sampling: the root span's decision is inherited by child spans. If agent runs are nested in HTTP handlers and you do not want every request traced, use a `tracesSampler` that selects agent routes at 100% and applies the normal baseline elsewhere.

## 2. Replace the naive reviewer prompt

The article's v1 reviewer received the entire inspection JSON. Across five rounds on the same fixture it used:

| Metric per round | v1 naive |
|---|---:|
| Input tokens | 258 |
| Output tokens | 300 |
| Total tokens | 558 |
| Model latency | 6.57 s |

The problem was not only cost: a confident report can look complete without any tool evidence behind it.

## 3. Add an output contract and fallback

The v2 reviewer receives only the findings list, not the full inspection JSON. Require the report to quote at least one finding verbatim. If it does not:

1. Set `output.valid=false`.
2. Set `fallback.used=true`.
3. Serve a deterministic template report instead of the model output.

The same five-round fixture produced:

| Metric per round | v2 guarded | Change |
|---|---:|---:|
| Input tokens | 124 | -52% |
| Output tokens | 209 | -30% |
| Total tokens | 333 | -40% |
| Model latency | 4.81 s | -27% |
| Fallbacks triggered | 0/5 | Contract held |

## Limits

Five rounds on one fixture are a small sample. The traces demonstrate what happened in those runs; they do not prove that every future report will be grounded. Keep deterministic validation and fallback behavior as the enforcement mechanism, with tracing as the evidence layer.

## References

- [RSS article: night-shift agent tracing and output contract](https://dev.to/fangyinchengit/my-night-shift-agent-lied-about-finishing-sentry-traces-showed-me-exactly-where-3llb)
- [Sentry Python manual agent instrumentation](https://docs.sentry.io/platforms/python/agent-tracing/manual-instrumentation/)
- [Sentry agent sampling strategies](https://docs.sentry.io/product/agents/sampling/)
- [Open-source tracing experiment linked by the article](https://github.com/fangyinchen-git/night-shift-sentry-tracing)

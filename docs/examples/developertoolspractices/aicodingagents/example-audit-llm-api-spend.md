---
title: Audit LLM API Spend by Feature, Model, and Status
diataxis: Example
domain: developer-tools-practices
topic: ai-coding-agents
source: DEV.to Tech News
source_url: https://dev.to/ivan_skinner/i-audited-my-ai-bill-line-by-line-half-of-it-was-calls-nobody-needed-omi
date: 2026-12-28
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- examples
---
# Group LLM usage logs by cost

The source's dollar amounts are explicitly simulated. The reusable part is the method: group calls by feature, model, and status, sort by cost, and look for calls that nobody needed.

Given a CSV with `feature`, `model`, `status`, and `cost` columns:

```python
import csv
from collections import defaultdict

totals = defaultdict(lambda: {"calls": 0, "cost": 0.0})

with open("usage.csv", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        key = (row["feature"], row["model"], row["status"])
        totals[key]["calls"] += 1
        totals[key]["cost"] += float(row["cost"])

for (feature, model, status), total in sorted(
    totals.items(), key=lambda item: item[1]["cost"], reverse=True
):
    print(f"{feature:20} {model:15} {status:8} "
          f"{total['calls']:6} calls  ${total['cost']:.2f}")
```

## Five waste categories to inspect

1. **Duplicate calls:** cache identical requests by a prompt hash so a repeated request does not incur another charge.
2. **Retry loops:** cap retries and retry only failures that can plausibly heal; permanent bad-input errors should fail fast.
3. **Repeated long context:** trim or summarize history instead of resending the same instructions and prior turns on every request.
4. **Wrong model for the job:** route classification, tagging, and short summaries to a smaller model and reserve large models for reasoning-heavy work.
5. **Unread background jobs:** remove scheduled reports nobody opens or run them on demand.

Sort by cost rather than call count: many cheap calls can be less expensive than a small number of large ones. The source explicitly labels its 10,000-call, $200, and $100 figures as simulated round numbers, not a real invoice; its five categories are a checklist, not measured savings for your account.

For a prompt-hash cache, reuse only deterministic requests without user-specific or sensitive context. Cap retries and retry only failures that can plausibly heal; permanent bad-input errors should fail fast.

## References

- [Original audit method and code](https://dev.to/ivan_skinner/i-audited-my-ai-bill-line-by-line-half-of-it-was-calls-nobody-needed-omi)
- [Related cost-measurement pitfalls](../../../explanations/developertoolspractices/aicodingagents/explanation-reference-six-pitfalls-coding-agent-cost-measurement.md)

## Grounding
Cross-checked on 2026-12-28 against the full DEV.to article, including its explicit simulated-numbers disclosure and the five waste categories. No private usage logs were accessed.

---
title: 'Invariant Check: Catching Facts Silently Corrupted by AI Text Rewrites'
diataxis: Example
domain: software-development
topic: ai-assisted-development
source: DEV.to Tech News
source_url: https://dev.to/zhi_tao_b865b48e9f97b71d0/catching-rewrites-that-silently-corrupt-your-text-1mch
date: 2026-12-07
keywords:
- knowledge-base
- ai-assisted-development
- software-development
- examples
---
# Invariant Check: Catching Facts Silently Corrupted by AI Text Rewrites

**Failure mode:** AI rewriting tools operate on tokens and will "smooth" facts that
must not change — none of these look like errors, so they ship:

| Input | Output | Verdict |
| --- | --- | --- |
| `12%` | `21%` | digit transposition |
| `3,000 words` | `3,000 characters` | unit swap |
| `[3]` | `[3, 4]` | invented citation |
| `2024-11-02` | `2024-02-11` | date scramble |
| `HTTP 429` | `HTTP 503` | status-code drift |

The author's real incident: a rewrite changed `12%` → `21%` in a pricing table; nobody
noticed for nine days — by then it was in the newsletter, the ads, and a partner deck.

**The pattern:** don't diff prose, compare *invariants* — extract the things that must
not change and compare the two sets. ~20 lines, no dependencies, tool-agnostic.

## Working snippet (TypeScript, from the article)

```js
const PATTERNS = {
  numbers: /\b\d+(?:[.,]\d+)?%?\b/g,
  units: /\b\d+(?:\.\d+)?\s?(?:ms|s|kb|mb|gb|px|em|rem|kg|km)\b/gi,
  dates: /\b(?:\d{4}-\d{2}-\d{2}|\d{1,2}\/\d{1,2}\/\d{2,4})\b/g,
  cites: /\[\d+(?:[-,]\d+)*\]/g,
  identifiers: /\b[A-Z]{2,}\b/g,
}
function invariants(text) {
  const out = {}
  for (const [key, re] of Object.entries(PATTERNS)) {
    out[key] = (text.match(re) ?? []).sort()
  }
  return out
}
function compare(before, after) {
  const problems = []
  for (const key of Object.keys(before)) {
    const lost = before[key].filter(x => !after[key].includes(x))
    if (lost.length) problems.push(`${key}: lost ${JSON.stringify(lost)}`)
  }
  return problems
}
```

Failure output looks like:

```
numbers: lost ["21%"]
cites:   lost ["[3]"]
units:   lost ["429 ms"]
```

## Wiring into a rewrite API call

Put the check in the **same function** that does the rewrite — it belongs to the
operation, not to a downstream QA stage:

```js
async function processDoc(doc) {
  const key = crypto.randomUUID()
  const output = await rewrite(doc.body, key)
  const problems = compare(invariants(doc.body), invariants(output))
  return problems.length ? { doc, output, problems } : { doc, output, problems: [] }
}
```

Two details from the article worth copying:

1. **Idempotency keys are not decoration.** Send `x-api-key`-style auth plus an
   `idempotency-key` header; if the request times out and you retry with the same key
   and body, you get the stored response back instead of paying twice (24 h replay
   window in the API shown, but this is a common API-gateway convention worth
   adopting for *any* retried paid call).
2. **The checker is the point, not the API.** Swap the rewrite endpoint for any other
   tool and the invariant comparison still works — the check is your guardrail, the
   model is a swappable detail.

## On failure, three moves (in order)

1. **Retry with smaller chunks** — long inputs give the model room to "help" with
   adjacent sentences.
2. **Reject and retry once** with a different tone setting. Retries are cheap;
   publishing a wrong number is not.
3. **Flag for a human** — pricing, legal, medical, anything with a citation should
   never be auto-rewritten.

## When this earns its keep

Bulk pipelines, CMS imports, newsletter/ads generation — anywhere one document
becoming ten makes manual review impossible. If you rewrite one paragraph, read it;
if you rewrite forty, test them.

## Related

- `explanation-unfaithful-work-reports-coding-agents.md` — same class of problem: LLM
  output that *looks* right and is silently wrong; the fix is the same idea (an
  independent check on verifiable invariants, not a review of prose).
- `explanation-garbage-in-verified-out-unreliable-verifier.md` — why the checker
  itself must be trustworthy.

## References

- [Catching Rewrites That Silently Corrupt Your Text (DEV.to)](https://dev.to/zhi_tao_b865b48e9f97b71d0/catching-rewrites-that-silently-corrupt-your-text-1mch)

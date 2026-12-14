---
title: 'Prefix-Sharded Static Indexes: Fuzzy-Screening 20k Registry Entries in <2ms
  CPU on Serverless Edge'
diataxis: Explanation
domain: cloud-infrastructure
topic: edge-compute
source: DEV.to Tech News
source_url: https://dev.to/webinstudioplugins/build-a-0-dependency-python-us-fda-phase-3-catalyst-20028-entry-ofac-sanctions-gleif-lei-1ba3
date: 2026-12-14
keywords:
- knowledge-base
- edge-compute
- cloud-infrastructure
- explanations
---
# Prefix-Sharded Static Indexes: Fuzzy-Screening 20k Registry Entries in &lt;2ms CPU on Serverless Edge

A general serverless-edge pattern: how to run name-similarity search over a large
public registry (here the ~20,000-entry US Treasury OFAC SDN/Consolidated lists) inside a
**10 ms CPU budget per request** (Cloudflare Workers Free Tier) — by moving almost all
work into an offline build and reducing query-time CPU to a couple of shard fetches plus
cheap rejections. *(Source is a vendor article for a 0-star repo published the same day —
the repo is verified to exist, but treat the benchmarks as author-reported.)*

![Four-stage edge screening architecture](prefix-sharded-edge-screening-architecture.svg)

## Why the naive approach dies

Loading all 8 official Treasury CSV exports (≈11.2 MB serialized JSON, 20,028 unique
entities, 21,342 aliases) per request and running fuzzy matching over every record
immediately blows the 10 ms CPU budget of a free-tier Worker isolate. The fix is not a
faster scorer — it is **shrinking the candidate set before any scoring happens**.

## Stage 1 — Offline: prefix-sharded index build

A daily build job (e.g. GitHub Actions) downloads the official CSVs, parses RFC 4180
fields, strips Unicode diacritics (NFKD), normalizes corporate legal prefixes/suffixes
(`Public Joint Stock Company`, `PJSC`, `LLC`, `GmbH`, `Inc`, `Ltd`, …), and emits ~29
compact static JSON files (~11.2 MB total, avg shard ~387 KB):

- `a.json` … `z.json` + `0.json` — entity records keyed by leading character.
- `wallets.json` — a case-insensitive O(1) hash map of sanctioned digital-currency
  addresses (1,063 addresses across 16 chains) so wallet checks never touch the fuzzy path.
- `meta.json` — the Treasury publish date and index counts, for audit determinism.

The key idea: **index each entry under every prefix a legitimate query could hit**:

- raw primary-name prefix (`"PUBLIC JOINT STOCK COMPANY SBERBANK OF RUSSIA"` → `p.json`);
- legal-noise-**stripped** prefix (`"sberbank of russia"` → `s.json`, so querying
  `"Sberbank"` finds it without scanning `p.json`);
- every alias prefix;
- inverted `"LAST, First"` individual names (`"PUTIN, Vladimir"` → both `p.json` and `v.json`).

## Stage 2 — Query time: fetch at most 3 shards, cache prepared forms

`getCandidateShardsForQuery()` deterministically picks **at most 3 shards** — raw prefix,
legal-stripped prefix, and the last/longest distinctive non-stopword token — and fetches
them **in parallel from the edge cache**. Prepared (normalized, tokenized) candidate
structs are lazily cached in an isolate-local `WeakMap` keyed by the cached array
reference, so repeat queries in the same isolate skip re-tokenization:

```js
const shardPrepCache = new WeakMap();
function getPreparedShard(records) {
  let prepared = shardPrepCache.get(records);
  if (prepared) return prepared;
  prepared = records.map((entry) => ({
    entry,
    primary: prepareCandidate(entry.n),
    aliases: Array.isArray(entry.a) ? entry.a.map(prepareCandidate) : [],
  }));
  shardPrepCache.set(records, prepared);
  return prepared;
}
```

## Stage 3 — Zero-allocation fast rejection before fuzzy scoring

Before touching Dice bigrams or Levenshtein DP tables, run an exact-token overlap check
plus a zero-allocation length-ratio guard (`lenRatio < 0.62` reject) and a leading-character
`charCodeAt` guard. Over 97% of non-matching candidates inside a shard exit in
nanoseconds (~&lt;1.5 ms over ~4,500 candidates, author-reported). Survivors get a weighted
score:

```
fuzzy_score = 0.42 * dice_bigram + 0.38 * levenshtein + 0.20 * token_jaccard
```

with deterministic boosts — exact normalized (100), legal-stripped exact core (98),
reordered token sets (96), distinctive brand prefix (90–93) — mapping to verdicts:
**BLOCK ≥ 90, REVIEW 75–89, CLEAR &lt; 75**.

## Stage 4 — Parallel orchestration + tamper-evident audit receipt

The request handler executes independent checks concurrently (LEI ownership lookup,
entity + parent screening, O(1) wallet map lookup, DNS A/MX/SPF/DMARC liveness), then
hashes the canonical decision payload into a deterministic **SHA-256 audit receipt** that
binds the verdict to the exact `treasuryPublishDate` and screening timestamp — turning a
fuzzy verdict into a replayable compliance artifact.

## Generalizable principles

1. **Move cost to the build**: static, pre-keyed shards served from CDN/edge cache turn a
   scan into 1–3 cache hits.
2. **Index under every query-reachable key** (raw, normalized, alias, inverted) so a
   bounded shard pick stays high-recall.
3. **Order scorers by cost**: exact → length/first-char guards → bigram/edit-distance only
   for survivors.
4. **O(1) hash maps for exact-match domains** (wallet addresses) never enter the fuzzy path.
5. **Deterministic hashing of the verdict** gives auditability for compliance pipelines.

## References

- Original article: [Build a 0-Dependency Python FDA Catalyst + 20,028-Entry OFAC Sanctions & GLEIF LEI Screener](https://dev.to/webinstudioplugins/build-a-0-dependency-python-us-fda-phase-3-catalyst-20028-entry-ofac-sanctions-gleif-lei-1ba3)
- Source repository (verified via search, 0 stars, created same day): [webinstudio-plugins/webin-mcp-starter-kits](https://github.com/webinstudio-plugins/webin-mcp-starter-kits)
- Related in KB: [Netlify Edge Functions on Firecracker MicroVMs](explanation-netlify-edge-functions-firecracker-microvms.md)

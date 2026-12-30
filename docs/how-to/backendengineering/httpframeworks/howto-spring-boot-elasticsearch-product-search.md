---
title: 'Spring Boot Product Search with Elasticsearch: Analysis, Autocomplete, and
  Reindexing'
diataxis: How-to Guide
domain: backend-engineering
topic: http-frameworks
source: DEV.to Tech News
source_url: https://dev.to/cratesium/no-results-found-building-product-search-that-actually-works-with-spring-boot-and-elasticsearch-54f6
date: 2026-12-29
keywords:
- knowledge-base
- http-frameworks
- backend-engineering
- how-to
---
# Spring Boot Product Search with Elasticsearch: Analysis, Autocomplete, and Reindexing

SQL `LIKE '%term%'` does not provide token analysis, typo tolerance, relevance ranking, or practical autocomplete. A production Elasticsearch setup should define mappings explicitly and keep the database as the source of truth.

## 1. Define analyzers and fields

The source uses an `edge_ngram` filter with `min_gram: 2` and `max_gram: 15` for an autocomplete analyzer. Index time creates prefixes; set `searchAnalyzer = "standard"` so the query itself is not n-grammed.

A product name can have three representations:

- `name`: normal full-text search with the standard analyzer;
- `name.autocomplete`: edge-n-gram prefix matching;
- `name.keyword`: exact sorting and aggregation.

Use the English analyzer for descriptions when stemming is wanted, and `keyword` fields for brand, category, stock, and other exact filters.

## 2. Control query relevance

The example uses `NativeQuery` with a boolean query:

```java
.multiMatch(mm -> mm
    .query(text)
    .fields("name^3", "brand^2", "description")
    .fuzziness("AUTO"))
```

Field boosting makes name matches stronger. `fuzziness: AUTO` handles human typos such as `iphne`; do not apply it indiscriminately to SKUs or exact identifiers. Put stock/category/brand conditions in `filter`, not `must`, so they do not affect score and can use the filter cache.

Autocomplete queries the n-gram subfield with a small page and source filter. Debounce frontend requests, for example around 150 ms.

## 3. Bound pagination and keep indexes fresh

Cap user-facing page depth. For exports or infinite scrolling, use `search_after` with a unique tiebreaker instead of deep `from + size` pagination.

Index changes after the database transaction commits using `@TransactionalEventListener(phase = AFTER_COMMIT)`. This avoids indexing rolled-back changes, but an app crash between commit and indexing can still lose an update. Use a transactional outbox, CDC, or periodic reconciliation when that gap matters.

## 4. Reindex through aliases

Never expose a real index name directly to the application. Point `@Document(indexName = "products")` at an alias and swap aliases atomically:

```bash
curl -X POST "localhost:9200/_aliases" \
  -H 'Content-Type: application/json' -d '{
    "actions": [
      { "remove": { "index": "products_v1", "alias": "products" } },
      { "add":    { "index": "products_v2", "alias": "products" } }
    ]
  }'
```

Keep the old index for rollback. Writes during a bulk copy can land only in the old index, so pause indexing, dual-write, or replay changes since the copy started. In production, manage index creation with scripts rather than letting Spring create a real index with the alias name.

## Checklist

- Explicit mappings and analyzers; avoid dynamic mapping in production.
- Separate text, autocomplete, and keyword fields.
- Boosting and fuzziness only on appropriate human-text fields.
- Filters in filter context; bounded pagination and `search_after`.
- Post-commit indexing plus drift reconciliation.
- Alias-based atomic reindexing with a rollback plan.

## References

- [Original DEV.to guide](https://dev.to/cratesium/no-results-found-building-product-search-that-actually-works-with-spring-boot-and-elasticsearch-54f6)
- [Elasticsearch analysis documentation](https://www.elastic.co/guide/en/elasticsearch/reference/current/analysis.html)
- [Elasticsearch aliases documentation](https://www.elastic.co/guide/en/elasticsearch/reference/current/indices-aliases.html)

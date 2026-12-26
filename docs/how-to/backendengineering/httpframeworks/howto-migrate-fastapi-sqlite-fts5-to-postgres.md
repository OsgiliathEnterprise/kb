---
title: Migrate FastAPI Full-Text Search from SQLite FTS5 to PostgreSQL
diataxis: How-to Guide
domain: backend-engineering
topic: http-frameworks
source: DEV.to Tech News
source_url: https://dev.to/athlawange/migrating-a-fastapi-sqlite-fts5-app-to-supabase-postgres-without-breaking-local-fallback-16gl
date: '2026-12-26'
keywords:
- knowledge-base
- http-frameworks
- backend-engineering
- how-to
---
# Migrate FastAPI Full-Text Search from SQLite FTS5 to PostgreSQL

## Goal

Move a FastAPI prototype from local SQLite WAL + FTS5 to Supabase Postgres while preserving local development, search behavior, and the existing data-access layer.

## Procedure

1. **Replace FTS5 with a stored generated `TSVECTOR` and a GIN index.** Concatenate fields with `coalesce` so a `NULL` in one field does not null the whole document.

```sql
CREATE TABLE IF NOT EXISTS public.money_fts (
    entity_type TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    title TEXT NOT NULL,
    subtitle TEXT NOT NULL DEFAULT '',
    content TEXT NOT NULL DEFAULT '',
    meta TEXT NOT NULL DEFAULT '',
    search_tsv TSVECTOR GENERATED ALWAYS AS (
        to_tsvector('english', coalesce(title, '') || ' ' ||
                    coalesce(subtitle, '') || ' ' || coalesce(content, ''))
    ) STORED,
    PRIMARY KEY (entity_type, entity_id)
);

CREATE INDEX IF NOT EXISTS idx_money_fts_tsv
    ON public.money_fts USING GIN (search_tsv);
```

2. **Protect the Supabase data API.** Enable Row Level Security on public tables. The article's FastAPI backend connects directly with `DATABASE_URL`; RLS is still needed when the unauthenticated Data API is exposed.

3. **Add a compatibility layer instead of rewriting all SQL at once.** The article wraps `psycopg2` with `RealDictCursor` and translates SQLite `?` placeholders to PostgreSQL `%s` placeholders. For production code, prefer explicit dialect-specific queries or a real adapter: blindly replacing `?` also rewrites question marks inside string literals.

4. **Implement the Postgres search path.** Use `websearch_to_tsquery` for user input, `ts_rank` for ordering, and `ts_headline` for snippets. Keep the SQLite fallback on FTS5 `MATCH`, `bm25`, and `snippet`, with the same result shape.

```sql
SELECT entity_type, entity_id, title, subtitle,
       ts_headline('english', content,
                   websearch_to_tsquery('english', %s),
                   'StartSel=<mark>, StopSel=</mark>, MaxWords=18, MinWords=5') AS snippet,
       ts_rank(search_tsv, websearch_to_tsquery('english', %s)) AS rank
FROM money_fts
WHERE search_tsv @@ websearch_to_tsquery('english', %s)
ORDER BY rank DESC
LIMIT %s;
```

5. **Fix deployment dependencies.** If any route uses `Form(...)` or `UploadFile`, include `python-multipart>=0.0.9`; the article hit Render's `RuntimeError: Form data requires "python-multipart" to be installed` otherwise.

## Verification checklist

- Run with `DATABASE_URL` unset to prove the SQLite fallback still works.
- Run against Postgres and compare matches, ranking, snippets, and updates after `INSERT`/`UPDATE`.
- Test phrases, quoted input, and rows containing `NULL` in indexed fields.
- Verify RLS policies and the direct-backend/Data API access paths separately.
- Deploy with form-upload routes and confirm `python-multipart` is present.

## PostgreSQL details and safety

- A stored generated `TSVECTOR` is recomputed on writes and avoids repeating `to_tsvector` during index checks. An expression GIN index is a valid smaller-disk alternative, but queries must use the same explicit text-search configuration as the index.
- `websearch_to_tsquery` accepts raw user input without raising tsquery syntax errors and supports quoted phrases, `or`, and negation. Test those behaviors rather than assuming SQLite `MATCH` semantics will match exactly.
- `ts_headline` uses the raw document, not the `tsvector`, and can be slower. PostgreSQL explicitly warns that its output is not guaranteed to be safe for direct HTML inclusion; sanitize or remove markup before rendering snippets.
- The article's compatibility wrapper also has an `ILIKE` fallback. Keep that fallback behind the same result-shape interface and test it separately from the PostgreSQL search path.

## Related notes

- [Build a Full-Text Search Engine with SQLite FTS5](../../programming/databases/howto-build-full-text-search-sqlite-fts5.md)
- [PostgreSQL RLS database-enforced authorization](../../../explanations/identitysecurity/authorization/explanation-postgres-rls-database-enforced-authorization.md)

## References

- [DEV.to: Migrating a FastAPI + SQLite FTS5 App to Supabase Postgres](https://dev.to/athlawange/migrating-a-fastapi-sqlite-fts5-app-to-supabase-postgres-without-breaking-local-fallback-16gl) — original article
- [PostgreSQL documentation: Tables and Indexes](https://www.postgresql.org/docs/current/textsearch-tables.html) — stored generated columns versus expression indexes
- [PostgreSQL documentation: Controlling Text Search](https://www.postgresql.org/docs/current/textsearch-controls.html) — query parsing, ranking, headlines, and the XSS warning
- [PostgreSQL documentation: Text Search Functions and Operators](https://www.postgresql.org/docs/current/functions-textsearch.html) — `websearch_to_tsquery`, `ts_rank`, and `ts_headline`
- [Supabase: Full Text Search](https://supabase.com/docs/guides/database/full-text-search) — generated-column and GIN-index examples

---
title: 'Offset Paging Tiebreaks: Table-Level Uniqueness Is Not Result-Level Uniqueness'
diataxis: Explanation
domain: programming
topic: databases
source: DEV.to Tech News
source_url: https://dev.to/dataio_4921/postgresql-page-boundaries-is-your-tiebreak-unique-4hkf
date: 2026-12-14
keywords:
- knowledge-base
- databases
- programming
- explanations
---
# Offset Paging Tiebreaks: Table-Level Uniqueness Is Not Result-Level Uniqueness

PostgreSQL's `LIMIT` documentation recommends ordering results uniquely so page boundaries are predictable, suggesting you append a unique key to break ties ([postgresql.org/docs/18/queries-limit.html](https://www.postgresql.org/docs/18/queries-limit.html)). The trap: that advice is about the **ordered result**, not the base table. When a query joins a one-to-many child table, the driving table's primary key can be unique in its table and still **repeat in every returned row of a parent with multiple children** — leaving the page boundary undetermined even after the full `ORDER BY` list is applied.

## The two positions

| Question | Append parent PK | Require result-level uniqueness |
|---|---|---|
| What must be unique? | Parent primary key | Tiebreak values of every returned row |
| Where is it verified? | Parent table definition | The joined result set |
| Effect on tied boundaries | Removes timestamp ties only | Removes residual ties when key is distinct |
| Effect on deep-page cost | None — `OFFSET` still computes skipped rows | None |
| Main risk | Duplicated keys survive the join | Wider sort key, more analysis |

## Worked example (invented rows, calculated outcomes)

`orders`: (900, 2026-02-28 08:00), (901, 2026-03-01 09:00), (902, 2026-03-02 09:00).
`order_items`: (900, line 1), (901, line 1), (901, line 2), (902, line 1). Page size 2.

**Query A** — `ORDER BY created_at, orders.id`: rows `(901,1)` and `(901,2)` produce the *identical* sort key `(2026-03-01 09:00, 901)`. The ordering is not total: page 1's second row is one of the two tied rows, unspecified — and page 2 (offset 2) can repeat the very row page 1 already showed.

**Query B** — `ORDER BY created_at, orders.id, order_items.line_no`: all four keys `(08:00,900,1)`, `(09:00,901,1)`, `(09:00,901,2)`, `(09:02...)` distinct → four rows across two pages with no repetition and no omission.

**Counterexample that survives even Query B:** insert order 903 dated *before* the current page 1, then re-request page 2 (offset 2). The row set shifted; a client holding page 1 now receives `(901,1)` a second time. A tiebreak governs **order within a row set; it does not freeze membership across requests** — exactly the "given set of rows" caveat attached to the docs' advice.

## The five-step decision rule

1. Write out the full ordering list; mark which columns can tie for distinct result rows.
2. Add the intended tiebreak and ask whether it is distinct **for every row of the result**, not the base table.
3. If the query joins a child table without aggregation and without a predicate provably yielding ≤1 child per parent, **assume the parent key repeats**.
4. Expand the tiebreak to a child-level key (parent + child line), or aggregate to one row per parent before paging.
5. Read-only observation check over the same `FROM`/`WHERE` row set: compare `COUNT(*)` with `COUNT(DISTINCT <tiebreak expr>)`.

Step-5 caveats: `COUNT(DISTINCT ...)` **ignores NULLs**, so a nullable composite tiebreak needs its null components inspected directly; a zero-row result is trivially "equal" counts; and equality of counts is evidence about uniqueness, not proof that an untested execution produced the expected page.

## Common failure modes

- **Trusting table-level uniqueness** through a join — ties the parent schema cannot reveal.
- **Applying `DISTINCT` after the page is cut** — dedup after `LIMIT` shortens a page; it cannot restore rows the limit removed. Deduplicate/aggregate *before* the boundary.
- **Nullable tiebreak columns** — NULL components stay tied and are invisible to `COUNT(DISTINCT)`.
- **Assuming a child-column `WHERE` guarantees one row per parent** — a filter on an item attribute can still leave multiple matching children; only a predicate shown to yield at most one match removes the duplication.

Complements [OFFSET vs Keyset Cursors](explanation-keyset-pagination-offset-drift.md): that note covers *cursor vs offset* membership drift; this one covers *total-order establishment within a fixed row set*, which both paging styles require.

## References

- [PostgreSQL Page Boundaries: Is Your Tiebreak Unique? — DEV.to](https://dev.to/dataio_4921/postgresql-page-boundaries-is-your-tiebreak-unique-4hkf)
- [PostgreSQL 18 docs: LIMIT/OFFSET](https://www.postgresql.org/docs/18/queries-limit.html)
- Related in KB: [OFFSET vs keyset cursors](explanation-keyset-pagination-offset-drift.md), [ROW_NUMBER/RANK/DENSE_RANK top-N](explanation-row-number-rank-dense-rank-top-n.md)

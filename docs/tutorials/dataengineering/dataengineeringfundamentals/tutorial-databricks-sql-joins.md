---
title: Databricks SQL Joins with Unmatched Rows
diataxis: Tutorial
domain: data-engineering
topic: Data-Engineering-Fundamentals
source: DEV.to Tech News
source_url: https://dev.to/stefanko-ch/learn-databricks-sql-part-10-join-inner-left-right-full-cross-22af
date: '2026-12-29'
keywords:
- knowledge-base
- Data-Engineering-Fundamentals
- data-engineering
- tutorials
---
# Databricks SQL Joins with Unmatched Rows

This tutorial uses the article's bike-rental example: `bikes.home_station_id` references `stations.station_id`. Eleven bikes have a station, bike 11 has none, and the Littau station has no bike. Those two unmatched rows make the differences between join types visible.

The queries and result counts are source-reported from Databricks SQL; they were not independently executed here.

## Inner join: keep only matches

```sql
SELECT b.bike_id, b.model, s.name AS station
FROM bikes AS b
JOIN stations AS s
  ON b.home_station_id = s.station_id
ORDER BY b.bike_id;
```

`JOIN` alone means `INNER JOIN`. Only the eleven matching pairs remain; bike 11 and Littau disappear. Aliases are important when both tables contain the same column name. The article shows Databricks raising `AMBIGUOUS_REFERENCE` for unqualified `customer_id`, and `UNRESOLVED_COLUMN.WITH_SUGGESTION` when the original table name is used after aliasing `bikes AS b`.

## Left join: preserve the left table

```sql
SELECT b.bike_id, b.model, s.name AS station
FROM bikes AS b
LEFT JOIN stations AS s
  ON b.home_station_id = s.station_id
ORDER BY b.bike_id;
```

All twelve bikes remain. Bike 11 appears with `NULL` for `station`; Littau is still absent because the right table does not drive the result.

## Right join: preserve the right table

```sql
SELECT b.bike_id, b.model, s.name AS station
FROM bikes AS b
RIGHT JOIN stations AS s
  ON b.home_station_id = s.station_id
ORDER BY s.station_id, b.bike_id;
```

All six stations remain, including Littau with `NULL` bike fields. Bike 11 is absent. Swapping the tables and using `LEFT JOIN` produces the same rows, but starting with the table that must be preserved makes the intent clearer.

## Full join: preserve both tables

```sql
SELECT b.bike_id, b.model, s.name AS station
FROM bikes AS b
FULL JOIN stations AS s
  ON b.home_station_id = s.station_id
ORDER BY s.station_id NULLS LAST, b.bike_id;
```

The result has thirteen rows: eleven pairs, Littau without a bike, and bike 11 without a station. `NULLS LAST` makes the unmatched station row deterministic in the ordering.

## Cross join and `USING`

A cross join returns every row of the left table paired with every row of the right table; it has no `ON` condition:

```sql
SELECT *
FROM bikes AS b
CROSS JOIN stations AS s;
```

When both inputs use the same key name, `USING` can shorten the predicate and return that key once:

```sql
SELECT *
FROM a
JOIN b USING (id);
```

This is equivalent to `a.id = b.id` for the listed column, but it does not remove the need to qualify other ambiguous columns.

## Practical checks

- `LEFT JOIN` answers “keep every left row”; `RIGHT JOIN` answers “keep every right row.”
- A full join is the union of matched rows and unmatched rows from both sides.
- `NULL = NULL` is not true; the article links Databricks documentation on null semantics and the `<=>` null-safe comparison operator.
- Use aliases consistently after introducing them, and inspect row counts when a join unexpectedly drops data.

The article provides runnable statements and expected results in its companion repository.

## References

- [DEV.to tutorial with queries and result tables](https://dev.to/stefanko-ch/learn-databricks-sql-part-10-join-inner-left-right-full-cross-22af)
- [Databricks SQL JOIN syntax](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-qry-select-join)
- [Databricks NULL semantics](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-null-semantics)
- [Companion query repository](https://github.com/stefanko-ch/learn-databricks-sql/tree/main/parts/10_join)

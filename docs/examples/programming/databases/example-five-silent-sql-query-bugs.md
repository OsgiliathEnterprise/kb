---
title: Five silent SQL query bugs with a tiny shop dataset
diataxis: Example
domain: programming
topic: databases
source: DEV.to Tech News
source_url: https://dev.to/mossab_arektout/these-5-sql-queries-are-wrong-your-database-wont-tell-you-3pb6
date: 2026-12-31
keywords:
- knowledge-base
- databases
- programming
- examples
---
# Five silent SQL query bugs with a tiny shop dataset

The source article demonstrates queries that return plausible but wrong answers without raising an error. The tiny shop dataset makes each result hand-checkable. The examples below use SQLite-style SQL.

```sql
CREATE TABLE customers (id INTEGER, name TEXT);
INSERT INTO customers VALUES (1,'Amina'),(2,'Leo'),(3,'Sara'),(4,'Tom');

CREATE TABLE orders (id INTEGER, customer_id INTEGER, total INTEGER, status TEXT, coupon TEXT);
INSERT INTO orders VALUES
  (1, 1,    100, 'paid',     'WELCOME10'),
  (2, 1,    50,  'paid',     NULL),
  (3, 2,    80,  'refunded', 'SUMMER'),
  (4, NULL, 30,  'paid',     NULL);

CREATE TABLE items (order_id INTEGER, product TEXT);
INSERT INTO items VALUES
  (1,'mug'),(1,'pen'),(1,'bag'),
  (2,'mug'),(3,'lamp'),(4,'pen');
```

Order 4 is a guest checkout with no customer. It is useful precisely because it introduces a `NULL` customer ID.

## 1. `NOT IN` can be poisoned by `NULL`

This query asks for customers who never ordered, but returns no rows because the subquery contains `NULL` and SQL comparisons with `NULL` are not `TRUE`.

```sql
SELECT name FROM customers
WHERE id NOT IN (SELECT customer_id FROM orders);
-- wrong: zero rows
```

Use `NOT EXISTS` for a null-safe anti-join:

```sql
SELECT name FROM customers c
WHERE NOT EXISTS (
  SELECT 1 FROM orders o WHERE o.customer_id = c.id
);
-- Sara, Tom
```

## 2. A join can multiply an aggregate

Joining orders to items before summing totals counts order 1 three times because it has three items. The result is 460 instead of 260.

```sql
SELECT SUM(o.total)
FROM orders o
JOIN items i ON i.order_id = o.id;
-- wrong: 460
```

Aggregate the orders before joining, or choose a different query grain. `SUM(DISTINCT o.total)` is not a general fix: two orders with the same total would be collapsed into one.

```sql
SELECT SUM(total) FROM orders;
-- 260
```

## 3. Put `LEFT JOIN` conditions in the join

A `WHERE o.status = 'paid'` clause removes the unmatched rows produced by a `LEFT JOIN`, so customers with zero paid orders disappear.

```sql
SELECT c.name, COUNT(o.id)
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id
WHERE o.status = 'paid'
GROUP BY c.id, c.name;
-- wrong for the intended report: only Amina, 2
```

Move the status predicate into `ON`:

```sql
SELECT c.name, COUNT(o.id)
FROM customers c
LEFT JOIN orders o
  ON o.customer_id = c.id AND o.status = 'paid'
GROUP BY c.id, c.name;
-- Amina 2, Leo 0, Sara 0, Tom 0
```

## 4. Handle `NULL` in inequality predicates

This query intended to count orders that did not use `WELCOME10`, but returns 1 instead of 3 because orders with no coupon have `NULL`.

```sql
SELECT COUNT(*) FROM orders
WHERE coupon <> 'WELCOME10';
-- wrong: 1
```

Make the missing-coupon case explicit:

```sql
SELECT COUNT(*) FROM orders
WHERE coupon <> 'WELCOME10' OR coupon IS NULL;
-- 3
```

## 5. Avoid integer division in ratios

Both counts are integers, so `1 / 4` becomes 0 before multiplication by 100. The refund rate is therefore reported as 0 instead of 25%.

```sql
SELECT COUNT(CASE WHEN status = 'refunded' THEN 1 END) / COUNT(*) * 100
FROM orders;
-- wrong: 0
```

Multiply by a decimal first:

```sql
SELECT COUNT(CASE WHEN status = 'refunded' THEN 1 END) * 100.0 / COUNT(*)
FROM orders;
-- 25.0
```

The exact behavior can be database-dependent: the source notes that SQLite and PostgreSQL drop decimals in this expression while MySQL keeps them.

## Testing practice

Use tiny datasets with deliberately awkward rows: a `NULL` in every nullable column, an order with several items, a customer with no orders, and a ratio that is not a whole number. Count the expected answer by hand before running the query.

Related KB notes: [NULL anti-join trap](../../../explanations/programming/databases/explanation-sql-not-in-null-trap.md) and [JOIN fan-out doubles report totals](../../../explanations/programming/databases/explanation-join-fanout-doubles-report-totals.md).

## References

- [DEV.to: These 5 SQL queries are wrong. Your database won't tell you.](https://dev.to/mossab_arektout/these-5-sql-queries-are-wrong-your-database-wont-tell-you-3pb6)

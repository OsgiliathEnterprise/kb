---
title: 'SQL and DBMS Fundamentals: Joins, Indexes, Normalization, and Transactions'
diataxis: Tutorial
domain: programming
topic: databases
source: DEV.to Tech News
source_url: https://dev.to/manswi_wankhade/sql-dbms-a-practical-learning-guide-for-engineering-students-kbo
date: '2026-12-30'
keywords:
- knowledge-base
- databases
- programming
- tutorials
---
# SQL and DBMS Fundamentals

A DBMS stores and retrieves data; a relational DBMS organizes data in tables with rows and columns. SQL is the query language used to define, query, and change that data. This tutorial turns the DEV.to learning guide into a small PostgreSQL-style exercise.

## 1. Relational model and keys

A table represents an entity such as a student or course. A **primary key** uniquely identifies a row; a **foreign key** references a row in another table. Constraints make invalid relationships fail instead of silently creating inconsistent data.

```sql
CREATE TABLE students (
  student_id INTEGER PRIMARY KEY,
  full_name VARCHAR(100) NOT NULL,
  email VARCHAR(255) UNIQUE
);

CREATE TABLE courses (
  course_id INTEGER PRIMARY KEY,
  course_name VARCHAR(100) NOT NULL
);

CREATE TABLE enrollments (
  student_id INTEGER NOT NULL REFERENCES students(student_id),
  course_id INTEGER NOT NULL REFERENCES courses(course_id),
  grade NUMERIC(5,2),
  PRIMARY KEY (student_id, course_id)
);
```

The composite primary key on `enrollments` prevents the same student from being enrolled twice in the same course.

## 2. Joins: inner and outer

Use an explicit `JOIN ... ON` clause and qualify column names. An inner join returns only matching rows; a left outer join keeps unmatched rows from the left table.

```sql
SELECT s.full_name, c.course_name, e.grade
FROM students AS s
JOIN enrollments AS e ON e.student_id = s.student_id
JOIN courses AS c ON c.course_id = e.course_id;
```

To keep students who have not enrolled, use a left join:

```sql
SELECT s.full_name, c.course_name
FROM students AS s
LEFT JOIN enrollments AS e ON e.student_id = s.student_id
LEFT JOIN courses AS c ON c.course_id = e.course_id;
```

The PostgreSQL documentation's key distinction is that an inner join discards unmatched rows, while a left outer join produces `NULL` values for unmatched right-side columns.

## 3. Aggregation with GROUP BY

Count enrollments per course, including courses with zero enrollments:

```sql
SELECT c.course_name, COUNT(e.student_id) AS enrollment_count
FROM courses AS c
LEFT JOIN enrollments AS e ON e.course_id = c.course_id
GROUP BY c.course_id, c.course_name
ORDER BY enrollment_count DESC;
```

Use `COUNT(e.student_id)`, not `COUNT(*)`, when the left join should produce zero for a course with no matching enrollment.

## 4. Indexes trade lookup speed for write and storage cost

An index can accelerate selective lookups and joins. Add one when queries repeatedly filter or join on that column:

```sql
CREATE INDEX idx_enrollments_student
ON enrollments(student_id);

EXPLAIN
SELECT * FROM enrollments WHERE student_id = 42;
```

Indexes also consume storage and add work to inserts, updates, and deletes. Inspect the query plan with the database's `EXPLAIN` facility rather than assuming an index always helps. The PostgreSQL index documentation describes B-tree, hash, GiST, GIN, SP-GiST, BRIN, multicolumn, expression, partial, and covering indexes as different design options.

## 5. Normalization in practice

Normalization reduces redundant data and update anomalies:

- **First normal form**: each attribute contains atomic values and each row is uniquely identifiable.
- **Second normal form**: non-key attributes depend on the whole key, not only part of a composite key.
- **Third normal form**: non-key attributes do not depend on other non-key attributes.

For example, storing a course name in every enrollment row repeats data. Keeping it in `courses` and referencing `course_id` avoids having to update every enrollment when the name changes.

## 6. Transactions and ACID

A transaction groups statements so they succeed or fail as a unit. ACID means atomicity, consistency, isolation, and durability.

```sql
BEGIN;
UPDATE students SET email = 'ada@example.com' WHERE student_id = 1;
-- verify the change and any related statements
COMMIT;
```

Use `ROLLBACK;` instead of `COMMIT;` when the change should be discarded. Constraints, foreign keys, and transaction boundaries work together to preserve consistency.

## 7. Practice

1. Insert two students and two courses, then create enrollments.
2. Write an inner join that lists each student's courses.
3. Write a left join that includes students without enrollments.
4. Count enrollments per course with `GROUP BY`.
5. Run `EXPLAIN` before and after adding `idx_enrollments_student`.
6. Start a transaction, change a row, and compare `ROLLBACK` with `COMMIT`.

## References

- [DEV.to article: SQL & DBMS — A Practical Learning Guide for Engineering Students](https://dev.to/manswi_wankhade/sql-dbms-a-practical-learning-guide-for-engineering-students-kbo)
- [PostgreSQL documentation: Joins Between Tables](https://www.postgresql.org/docs/current/tutorial-join.html)
- [PostgreSQL documentation: Indexes](https://www.postgresql.org/docs/current/indexes.html)

The SQL examples are PostgreSQL-style teaching examples. A SQLite in-memory smoke test passed for schema creation, inner/outer joins, aggregation, and index creation; PostgreSQL `EXPLAIN` was not run.

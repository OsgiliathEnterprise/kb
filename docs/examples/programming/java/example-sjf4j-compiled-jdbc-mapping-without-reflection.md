---
title: 'Example: SJF4J Compile-Time JDBC Mapping Without Reflection'
diataxis: Example
domain: programming
topic: java
source: DEV.to Tech News
source_url: https://dev.to/hannyu/jdbc-mapping-without-reflection-up-to-117x-faster-than-spring-jdbc-29k
date: 2026-12-01
keywords:
- knowledge-base
- java
- programming
- examples
---
# Example: SJF4J Compile-Time JDBC Mapping Without Reflection

## Overview
SQL execution is not the only cost of a database query — turning a `ResultSet` into Java objects costs time and memory too. This example demonstrates [SJF4J](https://github.com/sjf4j-projects/sjf4j), an open-source library that generates specialized mapping code at **compile time** via the `@CompiledJdbcMapper` annotation, eliminating per-row reflection.

## The Basic Example
Define a record:
```java
public record User(long id, String userName, int age) {}
```
Declare a mapper interface:
```java
@CompiledJdbcMapper
public interface UserMapper {
    UserMapper INSTANCE = CompiledInstances.create(UserMapper.class);

    List<User> users(ResultSet rs);
}
```
Use it — that's the whole API surface:
```java
List<User> users = UserMapper.INSTANCE.users(rs);
```
Column names such as `user_name` are automatically matched to `userName`. No XML, no handwritten mapping loops, no per-row reflection.

## Prepared Row Mapping (Controlling the Loop Yourself)
When you want explicit control over the row loop, column resolution still happens **once**, not per row:
```java
@CompiledJdbcMapper
public interface UserMapper {
    JdbcRowMapper<User> prepare(ResultSetMetaData metadata);
}

JdbcRowMapper<User> mapper = CompiledInstances
        .create(UserMapper.class)
        .prepare(rs.getMetaData());

while (rs.next()) {
    User user = mapper.map(rs);
    // process the user
}
```

## Benchmark Results (12-column result set, 1,000 rows fully materialized)
JMH, JDK 25, H2 on an AMD EPYC 7763 runner; measures result-set traversal and object mapping only (not SQL execution or network I/O):

| Target | vs. Spring JDBC | vs. MyBatis Explicit |
| --- | --- | --- |
| POJO | 14.32× | 10.57× |
| Record | **117.47×** | — |
| Map | 2.48× | 4.92× |

For Java records, SJF4J also allocated **50× less memory** than Spring's `DataClassRowMapper`.

## Why It Is Faster
Instead of discovering how to map objects at runtime, SJF4J generates specialized Java code at compile time. At runtime it: resolves column indexes once, reads values using typed JDBC getters, and creates objects directly — much closer to handwritten JDBC mapping than a general-purpose reflective mapper.

## Scope
SJF4J is **just mapping, not another ORM**: it does not replace your SQL framework or manage connections. Keep your SQL and JDBC code; compile the mapping.

- GitHub: [sjf4j-projects/sjf4j](https://github.com/sjf4j-projects/sjf4j)
- Docs: [sjf4j.org/docs/jdbc-mapping](https://sjf4j.org/docs/jdbc-mapping)
- [Full benchmark methodology](https://github.com/sjf4j-projects/sjf4j/blob/main/docs/performance/jdbc-mapping-benchmark.md)

## Relevance to Our Domain
A concrete data point for the "compile-time generation beats runtime reflection" pattern in Java data access — the same family of techniques as annotation processors and APT-based codegen. The 14.32× POJO number (not just the 117× record headline) is what matters for existing codebases, since most production rows map to POJOs. Open question worth checking before adoption: behavior with nullable columns, custom types, or mismatched column names — compile-time failure vs. slow runtime fallback.

## References
- [DEV.to: JDBC Mapping Without Reflection: Up to 117× Faster Than Spring JDBC](https://dev.to/hannyu/jdbc-mapping-without-reflection-up-to-117x-faster-than-spring-jdbc-29k)
- [SJF4J on GitHub](https://github.com/sjf4j-projects/sjf4j)

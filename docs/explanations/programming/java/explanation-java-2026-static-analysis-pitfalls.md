---
title: 'Java 2026 Static-Analysis Pitfalls: Optional, BigDecimal, Week-Year, and Locking'
diataxis: Explanation
domain: programming
topic: java
source: DEV.to Tech News
source_url: https://dev.to/pvsdev/top-10-noteworthy-java-errors-in-2026-4kcb
date: '2026-12-27'
keywords:
- knowledge-base
- java
- programming
- explanations
---
# Java 2026 Static-Analysis Pitfalls

A PVS-Studio roundup of bugs found in Quarkus, OpenAPI Generator, and other projects provides several compact language and concurrency lessons.

## `Optional#get()` before a null check

This code can throw before `param == null` is evaluated:

```java
return op.pathParams.stream()
    .filter(p -> p.paramName.equals(pathParam))
    .findFirst()
    .get();
```

`findFirst()` returns an empty `Optional` when no element matches, and `get()` throws `NoSuchElementException`. The later null check cannot handle that case. Express the intended failure directly:

```java
return op.pathParams.stream()
    .filter(p -> p.paramName.equals(pathParam))
    .findFirst()
    .orElseThrow(() -> new RuntimeException(
        "Bug: path param " + pathParam + " not found"));
```

## `new BigDecimal(double)` exposes the binary representation

Constructing `BigDecimal` from the `double` value `0.1` produces the exact binary floating-point expansion rather than the short decimal string. In the Quarkus example this could send a long representation to Redis instead of `0.1`.

Use `BigDecimal.valueOf(0.1)` when the intended value is the canonical decimal representation of the `double`, or use `new BigDecimal(Double.toString(value))` when constructing from that string is the explicit policy. Do not use binary `double` for exact decimal arithmetic without considering this conversion.

## `YYYY` is week-based-year, not calendar-year

```java
DateTimeFormatter.ofPattern("YYYY-MM-dd HH:mm:ss")
```

`YYYY` uses the year derived from the week-based-year field. Around New Year, it can differ from the calendar year. With ISO week rules, the article's example is 1 January 2027 being formatted with 2026 because that day belongs to ISO week 2026-W53; other locale/week rules can differ, so specify the formatter and locale when relying on this example. Use lowercase `yyyy` for calendar-year formatting.

## Unsafe double-checked locking

The roundup's Quarkus example assigns an empty `ArrayList` to a volatile field and populates it after the assignment. Another thread can observe a non-null reference and skip synchronization while seeing an empty or partially populated list. `volatile` does not make those later mutations atomic.

Build the list in a local variable and publish the reference only after initialization; prefer an immutable or otherwise safely published result.

## References

- [DEV.to/PVS-Studio: Top 10 noteworthy Java errors in 2026](https://dev.to/pvsdev/top-10-noteworthy-java-errors-in-2026-4kcb)

---
title: Parse Indian and international rupee amounts into integer paise
diataxis: Example
domain: programming
topic: kotlin
source: DEV.to Tech News
source_url: https://dev.to/eazyspend/100000-or-100000-parsing-and-storing-rupee-amounts-in-an-indian-expense-tracker-2pgj
date: '2026-12-30'
keywords:
- knowledge-base
- kotlin
- programming
- examples
---
# Parse Indian and international rupee amounts into integer paise

Store money as integer paise rather than floating-point rupees. The example accepts plain digits, international grouping such as `100,000`, and Indian grouping such as `1,00,000`, while rejecting malformed grouping instead of silently guessing.

## Kotlin/JVM example

```kotlin
import java.math.BigDecimal

private val GROUPED = Regex("""^(?:\d+|\d{1,3}(?:,\d{3})+|\d{1,2}(?:,\d{2})*,\d{3})(?:\.\d{1,2})?$""")
private val PLAIN = Regex("""^\d{1,9}(?:\.\d{1,2})?$""")

fun parsePaise(input: String): Long? {
    val s = input.trim()
    if (!GROUPED.matches(s)) return null
    val cleaned = s.replace(",", "")
    if (!PLAIN.matches(cleaned)) return null
    return BigDecimal(cleaned).movePointRight(2).longValueExact()
}
```

The first regular expression checks the accepted grouping shapes. The second limits the cleaned value to nine rupee digits and at most two decimal places. `BigDecimal.movePointRight(2)` converts rupees to paise exactly; `longValueExact()` preserves exactness and detects overflow rather than truncating.

## Test cases

| Input | Expected `parsePaise` result |
| --- | ---: |
| `100000` | `10000000` |
| `1,00,000` | `10000000` |
| `100,000` | `10000000` |
| `1499.5` | `149950` |
| `12,34,567.25` | `123456725` |
| `1,0,00` | `null` |
| `1,000.999` | `null` |
| `1234567890` | `null` |
| `-500` | `null` |

## Display with an Indian locale

Formatting should be separate from storage. On Android/JVM, a platform currency formatter can use the `en-IN` locale:

```kotlin
import java.math.BigDecimal
import java.text.NumberFormat
import java.util.Locale

val formatted = NumberFormat.getCurrencyInstance(Locale.forLanguageTag("en-IN"))
    .format(BigDecimal("100000.00"))
```

Test the actual output on target devices and fonts. Locale data, currency symbols, grouping, and glyph coverage can vary; the rupee sign is U+20B9.

## Verification and limits

- The source article and the Java 17 `BigDecimal` API documentation were retrieved successfully.
- The Kotlin snippet was not compiled locally because `kotlinc` is unavailable. Run the table above in the target Android/Kotlin runtime before adopting it.
- Check Unicode-digit behavior explicitly if Devanagari digits must be accepted; do not assume `\d` has the same behavior on every platform.
- The three supplementary web searches returned no results.

## References

- [EazySpend: parsing and storing Indian rupee amounts](https://dev.to/eazyspend/100000-or-100000-parsing-and-storing-rupee-amounts-in-an-indian-expense-tracker-2pgj)
- [Oracle Java 17 documentation: `BigDecimal`](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/math/BigDecimal.html)

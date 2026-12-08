---
title: 'Exhaustive Sweep: JavaScript trim() vs Postgres trim() Disagree on 24 Characters'
diataxis: Example
domain: programming
topic: databases
source: DEV.to Tech News
source_url: https://dev.to/daniel_pertu/javascripts-trim-and-postgress-trim-disagree-on-24-characters-and-our-has-a-proposal-rule-is-32dh
date: '2026-12-08'
keywords:
- knowledge-base
- databases
- programming
- examples
---
# Exhaustive Sweep: JavaScript trim() vs Postgres trim() Disagree on 24 Characters

A worked example of **parity-testing a rule implemented twice** — once in TypeScript, once in SQL — by sweeping the entire Basic Multilingual Plane instead of spot-checking. Same methodology family as the browser-oracle character-reference sweep in `programming/parsing-compilers`.

## The duplicated rule

A predicate deciding "does this campaign have a proposal?" existed twice: once in TS for a single object, once in SQL for a whole table.

```ts
// src/lib/offer.ts
export const hasOffer = (s) =>
  Boolean(s?.proposalSavedAt || s?.offer?.trim() || s?.ask?.trim());
```

```sql
-- src/lib/offer-sql.ts
(o->>'proposalSavedAt' is not null
 or coalesce(nullif(trim(o->>'offer'), ''), nullif(trim(o->>'ask'), '')) is not null)
```

They *read* as the same rule. They are **not** the same rule.

## Reproducing the divergence

Setup: throwaway **Postgres 17.11** in a temp dir, one table with a single `jsonb` column, 13 settings objects; the SQL and JS expressions unchanged. Six of 13 rows disagreed:

| Input `offer` | JS | SQL | Cause |
| --- | --- | --- | --- |
| a line feed `\n` | false | **true** | trim semantics |
| a tab | false | **true** | trim semantics |
| U+00A0 no-break space | false | **true** | trim semantics |
| U+3000 ideographic space | false | **true** | trim semantics |
| U+FEFF BOM | false | **true** | trim semantics |
| `proposalSavedAt = ""` | false | **true** | `""` is falsy in JS, but `"" is not null` in SQL |

Then the full sweep — every code unit U+0001..U+FFFF (minus 2,048 surrogates), comparing `trim()`-to-empty in JS vs `trim(chr(n)) = ''` in Postgres:

| Engine | Characters trimmed to empty |
| --- | --- |
| JavaScript | **25** (tab, LF, VT, FF, CR, space, U+00A0, U+1680, U+2000–U+200A, U+2028, U+2029, U+202F, U+205F, U+3000, U+FEFF) |
| Postgres `trim` | **1** (U+0020 only — unless you pass an explicit character list) |

**They agree on the space and nothing else: 24 disagreeing characters.**

Bonus divergences found on the way:
- `{"offer": 5}` — JS `hasOffer` **throws** `TypeError` (`5.trim` is not a function); SQL casts with `->>` and says true.
- An absent key behaves identically in both.

## Why it wasn't a live bug (and the weaker claim that saves it)

Two guards keep the engines in sync today:
1. Zod validation writes `z.string().trim().max(1000)` — JS trim runs **before** storage, so whitespace-only values are saved as `""` and SQL never sees a lone newline.
2. Every proposal-save path writes `proposalSavedAt` as an ISO date, making the first clause true anyway.

So the honest claim is not "the two functions agree" but "**they agree on every state the code can currently write** — and only as long as the validator holds."

## Why the sets differ: the actual specs

**JavaScript (ECMA-262 §22.1.3.32 TrimString):** whitespace = **WhiteSpace ∪ LineTerminator**. Table 33 WhiteSpace = U+0009, U+000B, U+000C, U+FEFF **plus every code point in Unicode general category Zs (Space_Separator)** — that's where U+0020, U+00A0, U+1680, U+2000–U+200A, U+202F, U+205F, U+3000 come from. Table 34 LineTerminator = U+000A, U+000D, U+2028, U+2029. 4 + 17 + 4 = the 25 characters the sweep found. The same set defines regex `\s`.

- **Intentional exclusion:** beyond the four named code points, ECMAScript *excludes* White_Space-property characters not in Zs — most notably **U+0085 (NEL)**, which most other engines do trim. (Rust's `char::is_whitespace` differs from JS's set in exactly two places: adds U+0085, drops U+FEFF.)
- **Unicode-version dependence:** the Zs set tracks the engine's Unicode version. ES2016's bump 5.1→8.0 moved U+180E (Mongolian Vowel Separator) out of Zs, flipping `"\u180E".trim().length` from 0 to 1. Even JS's "25" is versioned — a parity test pins it.

**PostgreSQL (docs §9.4.1):** `btrim(string [, characters])` "removes the longest string containing only characters in `characters` (**a space by default**)". Default = the single character U+0020, nothing else. The `characters` argument is a **set of individual characters** (case-sensitive), trimming stops at the first non-member, and any NULL argument returns NULL. So `trim()` in Postgres is a *different function shape* than `trim()` in JS: JS asks "is this Unicode whitespace?", Postgres asks "is this in my literal character list?".

## Concrete takeaways

- **A rule that exists twice is two rules.** The only way to know they agree is to give them the same inputs — exhaustively, if the input domain is enumerable. 13 rows + one sweep took a minute.
- Cheaper SQL-side fix: `o->>'offer' ~ '\S'` treats 24 of the 25 as blank (in a C.UTF-8 cluster) — but leaves **U+FEFF** (JS whitespace, Postgres `\s` doesn't match it) and **adds a locale dependency** `trim()` doesn't have. Not free.
- Empty-string vs NULL falsiness is a second semantic seam between JS and SQL, independent of trim.
- Parity tests belong in CI even when "no bug exists today": one test running the 25 whitespace characters plus structural cases through both implementations catches the day a validator changes.

## References

- Original article: [JavaScript's trim and Postgres's trim disagree on 24 characters (DEV.to)](https://dev.to/daniel_pertu/javascripts-trim-and-postgress-trim-disagree-on-24-characters-and-our-has-a-proposal-rule-is-32dh)
- Series predecessor: [Six predicates written twice, once in TypeScript and once in SQL (DEV.to)](https://dev.to/daniel_pertu/six-predicates-in-this-codebase-are-written-twice-once-in-typescript-and-once-in-sql-600)
- Spec: [ECMA-262 §12.2 White Space / §12.3 Line Terminators / §22.1.3.32 TrimString](https://tc39.es/ecma262/#sec-white-space)
- Spec: [PostgreSQL 9.4 String Functions and Operators (btrim/trim)](https://www.postgresql.org/docs/current/functions-string.html)
- [MDN: Lexical grammar — White space and Line terminators](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Lexical_grammar)
- Related in vault: [Browser-oracle sweep for HTML entity decoder](../parsingcompilers/example-browser-oracle-sweep-html-entity-decoder.md)

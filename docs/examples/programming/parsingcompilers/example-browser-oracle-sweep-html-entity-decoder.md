---
title: 'Browser-as-Oracle: Exhaustive Differential Sweep of an HTML Entity Decoder
  (1,114,118 Inputs)'
diataxis: Example
domain: programming
topic: parsing-compilers
source: DEV.to Tech News
source_url: https://dev.to/daniel_pertu/i-asked-a-browser-to-decode-all-1114118-numeric-character-references-and-our-27-line-decoder-43a4
date: 2026-12-08
keywords:
- knowledge-base
- parsing-compilers
- programming
- examples
---
# Browser-as-Oracle: Exhaustive Differential Sweep of an HTML Entity Decoder (1,114,118 Inputs)

A 27-line `decodeHtml` disagreed with a real browser on **2,082 of the 1,114,118 possible numeric character references** — and 2,049 of those differences turn user text into a failed `jsonb` write in Postgres. The transferable technique: **if a function stands in for a parser, find the real parser and run the whole input space through both.** Here the space is only ~1.1M values and the sweep takes seconds.

## The decoder under test

```ts
export function decodeHtml(s: string): string {
  return s.replace(/&(?:#(\d+)|#x([0-9a-f]+)|([a-z]+));/gi, (entity, dec, hex, name) => {
    if (name) return ENTITIES[name.toLowerCase()] ?? entity;
    const code = dec ? Number(dec) : parseInt(hex!, 16);
    return code <= 0x10ffff ? String.fromCodePoint(code) : entity;
  });
}
```

## The oracle and the sweep

A real page in a real browser, with a `<textarea>` as the parser: set `innerHTML` to `&#N;`, read `.value`. Sweep every `N` from 0 to 0x110005 and compare against `decodeHtml` on identical input:

| Result | Count |
|---|---|
| Inputs tried | 1,114,118 |
| Same answer | 1,112,035 |
| Different answer | 2,083 (→ **2,082 real**; one is the harness: textarea `.value` normalizes `\r` to `\n`) |

The 2,082 differences fall into exactly four groups:

| Group | Inputs | `decodeHtml` returns | Browser returns |
|---|---|---|---|
| Zero | `&#0;` (1) | NUL character | U+FFFD |
| Surrogates | `&#55296;`–`&#57343;` (2,048) | a lone surrogate | U+FFFD |
| C1 controls | `&#128;`–`&#159;` (27 of 32) | control character | Windows-1252 char (`&#128;` → `€`) |
| Past the end | `&#1114112;`+ (6 tried) | input unchanged | U+FFFD |

The C1 group is legacy Windows-1252 behavior the HTML standard still mandates (5 of 32 are undefined there, so both return the control char — agreement by accident). Hex references (`&#x...;`) sampled every 7th code point agreed on 158,862/159,159 — 297 ≈ 2,082/7, confirming one shared code path.

## The group that matters: lone surrogates poison `jsonb`

A lone surrogate is not a character, yet JS happily holds one and `JSON.stringify` escapes it (Node 24):

```js
JSON.stringify({ t: decodeHtml("a&#xD800;b") })
// '{"t":"a\\ud800b"}'
```

Feeding that to Postgres 17.11:

```sql
select '{"t":"a\ud800b"}'::jsonb;
-- ERROR:  invalid input syntax for type json
select '{"t":"a\u0000b"}'::jsonb;
-- ERROR:  unsupported Unicode escape sequence
```

So **2,049 of the 2,082 divergences (NUL + all 2,048 surrogates) are writes that fail** if a decoded string is ever stored in a `jsonb` column. Paired surrogates are fine (stored as one emoji). Caveat kept honest by the author: reachability was not audited — but the function's documented inputs are "API snippets, page markup and email bodies", i.e. other people's text.

Operational fallout, measured against PostgreSQL 16–18: the two failures carry **different SQLSTATEs** — a lone surrogate is `22P02` (`invalid input syntax for type json`) while NUL is `22P05` (`unsupported Unicode escape sequence`) — so code catching only 22P02 silently misses the NUL case. The `json` type accepts both escapes and **postpones** the damage: a `json` column stores `"\u0000"` happily and only `->>`/`->` explode later; and the `IS JSON` predicate calls both values *valid*, so an `IS JSON`-guarded `ALTER COLUMN ... TYPE jsonb` still aborts mid-migration. Sweep bad rows with `pg_input_is_valid(payload, 'jsonb')` and `pg_input_error_info(payload, 'jsonb')` instead of a raw cast. The root cause is legal JSON: RFC 8259 §8.2 explicitly permits lone-surrogate escapes and warns receivers behave unpredictably — so sanitize to U+FFFD client-side before insert, or reject early at the API boundary (as hatchet's `ValidateJSONB` now does, with a test that diffs the validator against a real `jsonb` cast rather than hand-written expectations).

## The fix (re-swept the same way)

Three conditions, matching the browser with U+FFFD:

```ts
const code = dec ? Number(dec) : parseInt(hex!, 16);
if (code === 0 || code > 0x10ffff || (code >= 0xd800 && code <= 0xdfff)) return "\uFFFD";
return String.fromCodePoint(code);
```

After the fix, the full 1,114,118-point sweep differs on only 28 inputs: the harness `\r` and the 27 C1 controls. It also newly matches the browser on `&#99999999999999999999;` (→ U+FFFD) and `&#000000000065;` (→ `A`). The old unit test asserting `&#99999999;` stays literal now contradicts the browser — rewrite the test to say what a browser says.

Out of scope (deliberately): the 2,231 **named** references (function knows 8; `&copy;` passes through; `&amp` without semicolon decodes in a browser but not here; the regex `i` flag makes `&Amp;` decode where a browser keeps it). In the site's own 106 pages only three entities occur (`&#x27;` ×5,071, `&amp;` ×2,584, `&quot;` ×1,186) — all decode identically; the risk lives in *foreign* input.

## Why the browser behaves that way: the standard is the real oracle

The 2,082 divergences are not browser quirks — the WHATWG HTML parsing standard's **numeric character reference end state** prescribes them verbatim (verified against the Living Standard, 2026-12-08): code `0x00` → U+FFFD (`null-character-reference` parse error), `> 0x10FFFF` → U+FFFD (`character-reference-outside-unicode-range`), surrogates → U+FFFD (`surrogate-character-reference`), and C1 controls `0x80`–`0x9F` (excluding ASCII whitespace and `0x0D`) are remapped through a fixed 27-row Windows-1252 table (`0x80`→€, `0x96`→–, `0x9F`→Ÿ, …); the remaining five (`0x81, 0x8D, 0x8F, 0x90, 0x9D`) are undefined in Windows-1252, so they pass through as control chars — the "agreement by accident" group from the sweep table. Corollary for the reuse pattern: sweep *against the spec's algorithm*, and use a browser sweep to prove your implementation meets it; parsers that skip the C1 table (early commonmark.js) silently disagree with every browser.

## Pattern to reuse

1. Identify the authoritative parser your hand-rolled function imitates (browser, DB engine, OS syscall).
2. Enumerate the *entire* input space when it's bounded (all code points, all protocol opcodes, all RFC grammar productions).
3. Diff mechanically; group divergences by code path, not by symptom.
4. Ship the fix through the **same sweep** as regression proof, and port divergences into unit tests that assert the oracle's answer.

## References

- **Original article (DEV.to):** [I asked a browser to decode all 1,114,118 numeric character references](https://dev.to/daniel_pertu/i-asked-a-browser-to-decode-all-1114118-numeric-character-references-and-our-27-line-decoder-43a4)
- **Companion post (code reading of the same decoder):** [Our HTML entity decoder is 27 lines](https://dev.to/daniel_pertu/our-html-entity-decoder-is-27-lines-knows-eight-names-and-will-hand-postgres-a-nul-byte-if-you-29hl)
- **Related KB note:** [The SQL NOT IN NULL Trap](../../../explanations/programming/databases/explanation-sql-not-in-null-trap.md)
- **WHATWG parsing spec (numeric character reference end state, C1 Windows-1252 table):** [HTML Standard §13.2.5.84](https://html.spec.whatwg.org/multipage/parsing.html)
- **jsonb Unicode rejection measured on PG 16/17/18 (SQLSTATEs, `pg_input_error_info`, `IS JSON` trap):** [Now-Next: invalid input syntax for type json](https://now-next.nl/en/insights/postgresql-invalid-input-syntax-for-type-json/)

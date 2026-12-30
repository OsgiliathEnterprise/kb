---
title: Why String Operations Are a Security and Data-Modeling Risk
diataxis: Explanation
domain: security-privacy
topic: web-security
source: HackerNews
source_url: https://boppreh.com/strings
date: '2026-12-29'
keywords:
- knowledge-base
- web-security
- security-privacy
- explanations
---
## Central argument

The article argues that raw strings are an in-band signaling channel: data, commands, markup, and structure can occupy the same representation. When an interpreter parses that representation, an attacker may change meaning by adding syntax rather than merely changing a value.

This is a useful design lens, but the article's claim that there are "only three good operations" on strings is an authorial rule of thumb, not a universal programming standard. Strings remain necessary for encoding, decoding, display, and many legitimate protocols.

## Command and data separation

SQL interpolation illustrates the problem:

```python
# Unsafe when user_id is untrusted.
cur.execute(f"SELECT * FROM users WHERE id = '{user_id}'")
```

The safe pattern keeps the SQL command separate from the value:

```python
cur.execute("SELECT * FROM users WHERE id = ?", (user_id,))
```

This matches the OWASP injection guidance: use parameterized queries or other safe APIs, and apply context-specific escaping only as an additional layer. Similar reasoning applies to shell commands, HTML, templates, URLs, and path construction.

The article also describes path construction with empty or malformed variables as a route to dangerous deletion behavior. That incident is source-reported; the general rule is to validate path components and avoid deleting from incompletely constructed paths.

![Raw strings versus structured data at an interpreter boundary](string-data-command-boundary.svg)

## Structured alternatives

Prefer arrays, numeric IDs, enums, tagged unions, and typed metadata when a raw string is not required. This reduces parsing ambiguity and gives callers explicit structure. For example, represent a list as an array instead of splitting a serialized string every time, and represent a record type as a tagged union instead of inferring it from delimiters.

## Unicode is not visual equality

The article highlights confusable characters, bidirectional overrides, and invisible code points. The Unicode confusables catalog confirms that similar-looking characters can depend on the font and context; visual inspection alone therefore does not establish semantic equality.

Applications should not rely only on rendering text to detect spoofing. Use explicit normalization and validation appropriate to the protocol, and treat bidi or invisible controls as security-relevant input.

## Practical design rules

- Keep commands and data separate through safe APIs.
- Validate structure at boundaries instead of repeatedly parsing ambiguous strings.
- Use typed identifiers and collections where possible.
- Treat Unicode confusables and invisible controls as a security input class.
- Do not describe every string operation as unsafe; the risk comes from interpreter/context confusion.

## References

- [Why I think strings are dangerous — boppreh.com](https://boppreh.com/strings)
- [OWASP Top 10: Injection](https://owasp.org/Top10/2025/A05_2025-Injection/)
- [Unicode confusables catalog](https://util.unicode.org/UnicodeJsps/confusables.jsp)

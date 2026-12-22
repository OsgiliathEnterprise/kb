---
title: 'Zero-PII Log Hygiene: Fix Sources and Preserve Null Semantics'
diataxis: How-to Guide
domain: security-privacy
topic: privacy-forensics
source: DEV.to Tech News
source_url: https://dev.to/kanta13jp1/zero-pii-log-hygiene-without-weakening-your-privacy-gates-batch-185-3ji6
date: '2026-12-22'
keywords:
- knowledge-base
- privacy-forensics
- security-privacy
- how-to
---
# Zero-PII Log Hygiene: Fix Sources and Preserve Null Semantics

When an automated privacy gate fails, do not weaken the rule or add an ad-hoc allowlist. Fix the source record and keep the guardrail intact. The article's incident involved a raw Windows temp-directory path in an old Markdown heading and a broken inline-code token; correcting those source defects restored the readiness check without changing `_PRIVACY_RULES`.

## Preserve the difference between zero and unknown

Use `0` only for a verified absence. Use `null` when a value has not been reported or cannot be verified. Mixing them corrupts downstream trends: zero means “verified none,” while null means “not yet reported.” Automated audit gates can pass or fail deterministically; unverified human-reported fields should remain `null` with their own gate `false`.

| Value | Meaning | Example |
| --- | --- | --- |
| `0` | The system verified that there were none | `disposed_count: 0` after a confirmed check |
| `null` | The value is unknown or unreported | `disposed_count: null` before the check runs |

## Avoid URL false positives in path redaction

A naive Windows drive-letter regex can match `s:/` inside `https://example.com` and corrupt the URL. The article's JavaScript example uses a negative lookbehind to avoid matching a URI scheme:

```js
const redactPaths = (s) =>
  s.replace(/(?<![A-Za-z0-9+.-])[A-Za-z]:[\\/][^\s]+/g, '[REDACTED_PATH]');
```

Always add preservation assertions alongside redaction tests. The following contract covers positive Windows-path cases and negative URL/relative-path cases:

```js
const cases = [
  ['C:\\Users\\alice\\Temp\\audit.log', '[REDACTED_PATH]'],
  ['https://example.com', 'https://example.com'],
  ['https://example.com/a', 'https://example.com/a'],
  ['relative/path', 'relative/path'],
];

for (const [input, expected] of cases) {
  if (redactPaths(input) !== expected) {
    throw new Error(`redaction contract failed for ${input}`);
  }
}
```

OWASP also recommends sanitizing CR, LF, and delimiter characters to prevent log injection and treating file paths as data that may need special handling. Test redaction, preservation, and log-injection behavior together rather than relying on one regex.

## References

- [Original DEV.to article](https://dev.to/kanta13jp1/zero-pii-log-hygiene-without-weakening-your-privacy-gates-batch-185-3ji6)
- [OWASP Logging Cheat Sheet: data to exclude and log injection](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

---
title: Redact API keys and PII before sending prompts to an LLM
diataxis: How-to Guide
domain: security-privacy
topic: llm-privacy
source: DEV.to Tech News
source_url: https://dev.to/pmcworkflow/how-to-safely-redact-api-keys-and-pii-before-sending-prompts-to-llms-2pj
date: '2026-12-26'
keywords:
- knowledge-base
- llm-privacy
- security-privacy
- how-to
---
# Redact API keys and PII before sending prompts to an LLM

Run a deterministic redaction pass locally before a code snippet or prompt leaves your machine. Replace secrets with typed, numbered placeholders so the model can still understand the surrounding code. Keep the placeholder-to-secret map in memory only; do not persist raw secrets in browser storage or prompt logs.

## Procedure

1. Identify high-risk values: provider keys, bearer tokens and JWTs, database connection-string passwords, private keys, emails, phone numbers, and tenant identifiers.
2. Apply rules in a deliberate order: known secret prefixes and structured tokens first, connection-string passwords next, then PII patterns.
3. Replace each value with a placeholder such as `[SECRET_1]` or `[EMAIL_1]`. Reuse the same placeholder when the same value occurs again.
4. Inspect the redacted text before sending it. Search for remaining `@`, `key`, `secret`, `token`, `Bearer`, and connection-string patterns.
5. Rehydrate placeholders only in a local, trusted context, or replace them with environment-variable references so the credential never returns to source code.

The following JavaScript implements the pattern with an in-memory `Map`:

```javascript
const RULES = [
  { label: "SECRET", regex: /\b(?:sk_live_|sk_test_|sk-|ghp_|xoxb-|AIza|AKIA)[A-Za-z0-9_\-]{12,}\b/g },
  { label: "JWT", regex: /\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b/g },
  { label: "DB_PASS", regex: /((?:postgres|mysql|mongodb(?:\+srv)?|redis):\/\/[^:\s]+:)([^@\s]+)(@)/gi, group: 2 },
  { label: "EMAIL", regex: /\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b/g },
  { label: "PHONE", regex: /\b(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?)\d{3}[-.\s]?\d{4}\b/g },
];

export function redactPrompt(input) {
  const map = new Map();
  const counts = {};
  let text = input;

  const toPlaceholder = (label, value) => {
    for (const [token, original] of map.entries()) {
      if (original === value) return token;
    }
    counts[label] = (counts[label] || 0) + 1;
    const token = `[${label}_${counts[label]}]`;
    map.set(token, value);
    return token;
  };

  for (const rule of RULES) {
    text = text.replace(rule.regex, (...args) => {
      if (rule.group === 2) {
        return `${args[1]}${toPlaceholder(rule.label, args[2])}${args[3]}`;
      }
      return toPlaceholder(rule.label, args[0]);
    });
  }
  return { redacted: text, map };
}
```

## Safety boundaries and verification

Regex redaction is a useful first pass, **not a guarantee** that a prompt is safe. It can miss novel key formats, over-redact ordinary numbers, or leak values embedded in structured data. For high-risk use, combine it with structured parsing, an allowlist of permitted fields, secret scanning, and a human review step. OWASP LLM08:2026 also advises that credentials, connection strings, and tokens should not be placed in hidden context or system prompts; treat model context as potentially discoverable and enforce critical controls outside the model.

The function was exercised with Node.js v22.22.3 using fake credentials and PII. Assertions confirmed that a fake Stripe key, database password, and email address were replaced and that the fake Stripe value remained available in the in-memory map. The test passed.

Related privacy notes: [[explanation-abstraction-vs-withholding-agent-privacy]] and [[howto-enforce-openrouter-zdr-and-tee-routing]].

## RSS enrichment — regex redaction gaps (2026-12-29)

A second DEV.to article tests the `ai-prompt-pii-patterns` library: it has 15 regexes and its own test suite passes 85/85, but passing tests do not cover every input. Intentional misses include undashed SSNs, lowercase IBANs, non-NANP phone numbers, and free-form names or street addresses. Prefixed labels such as `aws_secret_access_key` and `my_password` can evade the generic assignment pattern because the `\b` boundary does not match after an underscore; `xapp-` Slack tokens are also uncovered. Four-part version strings can be false-positive IPv4 addresses, while Luhn checksums reduce card-number noise.

Normalize input where possible, test the actual labels and prefixes in your stack, and review output before sending it. Keep the placeholder map local because it contains original values. `restoreResponse` only restores when the model preserves the exact placeholder; a rewritten placeholder such as `[EMAIL 1]` remains unrestored.

## References

- [DEV.to: Where regex PII redaction quietly misses](https://dev.to/certsimlab/where-regex-pii-redaction-quietly-misses-notes-from-testing-an-open-source-prompt-masker-4j72)
- [DEV.to: How to Safely Redact API Keys and PII Before Sending Prompts to LLMs — original RSS article](https://dev.to/pmcworkflow/how-to-safely-redact-api-keys-and-pii-before-sending-prompts-to-llms-2pj)
- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)
- [OWASP LLM08:2026 Hidden Context Exposure](https://genai.owasp.org/llm2026/llm082026-hidden-context-exposure/)
- [OWASP LLM Prompt Injection Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html)

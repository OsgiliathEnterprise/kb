---
title: Normalizing Phone Numbers to E.164 Deterministically with libphonenumber
diataxis: How-to Guide
domain: data-engineering
topic: Data-Quality
source: DEV.to Tech News
source_url: https://dev.to/andrewaidurham/how-to-normalize-validate-and-format-phone-numbers-to-e164-via-api-n8n-cloud-make-zapier-2dih
date: 2026-12-20
keywords:
- knowledge-base
- Data-Quality
- data-engineering
- how-to
---
# Normalizing Phone Numbers to E.164 Deterministically with libphonenumber

Phone numbers are one of the messiest fields in any CRM, lead list, or form export: the same number
arrives as `(415) 555-2671`, `415.555.2671`, `+1 415 555 2671`, `14155552671`, with extensions
(`ext. 99`, `x12`) and the European `00` dialling prefix mixed in. Messaging, CRM, and voice APIs
generally want **E.164** — leading `+`, country code, national number, no punctuation
(`+14155552671`) — sometimes the same digits without the `+`.

## Do not use an LLM for this

Cleaning numbers with an LLM costs per call and is **not deterministic**. In a real n8n forum thread
asking for "any country" E.164 conversion, the AI-generated answer got 2 of 9 examples right. Phone
normalization is a solved parsing problem: use Google's [libphonenumber](https://github.com/libphonenumber/libphonenumber)
(or a port such as phonelib for Rust, libphonenumber-csharp) and you get offline, reproducible
results with no per-lookup fee. The pattern below wraps such a parser in one HTTP call
(the source article uses an Apify actor built on libphonenumber, but the design applies to any
`parse → validate → format` endpoint or local library call).

## The record shape to emit — one row per input number

A good normalizer returns, for every input, all formats plus truth flags rather than a single
"fixed" string:

| Field | Example for `416-555-0123` (default region US) | Use |
|---|---|---|
| `e164` | `+14165550123` | canonical storage |
| `e164Digits` | `14165550123` | APIs that reject `+` |
| `international` | `+1 416-555-0123` | display |
| `national` | `(416) 555-0123` | display |
| `rfc3966` | `tel:+1-416-555-0123` | `tel:` links (extension as `;ext=`) |
| `countryCode` / `regionCode` | `1` / `CA` | routing, analytics |
| `numberType` | `MOBILE`, `FIXED_LINE`, `FIXED_LINE_OR_MOBILE`, `TOLL_FREE`, `VOIP` | SMS reachability hints |
| `isValid` / `isPossible` | `true` / `true` | quality gate |
| `extension` | `"99"` or `null` | kept separate, never glued into E.164 |
| `timezones` | `["America/Toronto"]` | outreach timing |
| `error` | `null` or parse message | bad rows never abort the batch |

Options worth having: `defaultRegion` for numbers lacking `+`, `stripPlus` for digit-only output,
`deduplicate` (compare by E.164 digits + extension), and CSV in/out with delimiter detection
(European exports commonly use `;`).

## Pitfalls the parser exposes (verified behaviors)

1. **`defaultRegion` changes the answer, not just the formatting.** `030 12345678` is a valid German
   number, but with `defaultRegion: "US"` and no `+`/`00` prefix it parses as a US number and comes
   back `isValid: false`. Set the region your list actually comes from, or preserve `+` in source
   data. `416-555-0123` is correctly detected as Canada even with a US default, because area-code
   metadata overrides the guess.
2. **Extensions are metadata, not digits.** `+49 30 123456 x12` → `e164: +4930123456`,
   `extension: "12"`, and the extension survives only in `rfc3966` as `tel:+49-30-123456;ext=12`.
   Gluing extensions into E.164 silently corrupts the number.
3. **Reserved/fiction ranges are invalid.** UK `07700 900xxx` (the drama-fiction range) returns
   `isValid: false` — correct behavior that naive regex checkers pass.
4. **`isValid` ≠ reachable.** Validation checks national numbering plans (format + length). It does
   not check that the line is in service, nor carrier/messaging-app status; `VOIP` numbers pass
   validation but may not receive SMS.
5. **Garbage must degrade per-row.** `"abc"` → `error: "could not parse..."`, `""` → `"empty phone
   number"`; invalid rows are flagged, not fatal — route them to a review queue instead of failing
   the batch.
6. **If you self-host the fetch of input URLs (e.g. a `csvUrl` parameter), block link-local
   addresses** — the reference implementation refuses URLs pointing at `169.254.169.254` (cloud
   metadata endpoint), a basic SSRF guard for any import-from-URL feature.

## Calling a normalization endpoint from automation tools

No-code tools cannot install Python packages, so one synchronous HTTP POST is the integration seam
(`run-sync-get-dataset-items`-style endpoints return the parsed rows in the response body):

```bash
curl -X POST "https://api.apify.com/v2/acts/aidurham~only-new-items/run-sync-get-dataset-items" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"mode": "phones", "defaultRegion": "GB", "phoneNumbers": ["020 7946 0958", "+33 1 42 68 53 00"]}'
```

```python
import os, requests
resp = requests.post(
    "https://api.apify.com/v2/acts/aidurham~only-new-items/run-sync-get-dataset-items",
    headers={"Authorization": f"Bearer {os.environ['APIFY_TOKEN']}"},
    json={"mode": "phones", "defaultRegion": "US", "deduplicate": True,
          "phoneNumbers": ["(415) 555-2671", "415.555.2671", "+44 20 7946 0958"]},
    timeout=120,
)
resp.raise_for_status()
for row in resp.json():
    print(row["input"], "->", row["e164"], row["isValid"], row["numberType"])
```

- **n8n Cloud**: HTTP Request node (POST + `Authorization: Bearer` header), body
  `"phoneNumbers": {{ JSON.stringify($input.all().map(i => i.json.phone)) }}`, then an IF node on
  `isValid` to split clean vs. review rows.
- **Make**: HTTP > Make a request module, same URL/headers, map the phone array into `phoneNumbers`,
  enable *Parse response*.
- **Zapier**: Webhooks by Zapier > Custom Request with a JSON body such as
  `{"csvUrl": "https://example.com/leads.csv", "phoneColumn": "mobile", "defaultRegion": "CA"}`.

Deterministic, offline parsing also makes pricing flat (per output row) instead of per-token, and
deduplicated inputs cost nothing — unlike LLM cleanup, the marginal cost trends to zero.

## Diagram

![E.164 normalization pipeline](e164-normalization-pipeline.svg)

## References

- Original post: [How to Normalize, Validate and Format Phone Numbers to E.164 via API](https://dev.to/andrewaidurham/how-to-normalize-validate-and-format-phone-numbers-to-e164-via-api-n8n-cloud-make-zapier-2dih)
- Parser rules reference: [libphonenumber on GitHub](https://github.com/libphonenumber/libphonenumber)
- Related in this vault: Data quality tools and cleansing for GenAI

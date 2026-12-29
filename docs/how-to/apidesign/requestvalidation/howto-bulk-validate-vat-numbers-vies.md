---
title: Bulk-Validate EU VAT Numbers with VIES Normalization, Retries, and Audit Proof
diataxis: How-to Guide
domain: api-design
topic: request-validation
source: DEV.to Tech News
source_url: https://dev.to/kanglee24/how-to-bulk-validate-eu-vat-numbers-with-official-audit-proof-gr-el-handling-via-vies-rest-api-4lh
date: 2026-12-22
keywords:
- knowledge-base
- request-validation
- api-design
- how-to
---
# Bulk-Validate EU VAT Numbers with VIES Normalization, Retries, and Audit Proof

The official VIES endpoint is `POST https://ec.europa.eu/taxation_customs/vies/rest-api/check-vat-number`. A production bulk validator needs more than a boolean `valid` response: it must normalize country codes, handle national-gateway failures without mislabeling them as invalid VAT numbers, and retain audit evidence.

## 1. Normalize inputs and preserve provenance

Handle these cases before calling VIES:

- **Greece:** ISO `GR` must be normalized to VIES `EL`.
- **United Kingdom / Northern Ireland:** distinguish `GB` from `XI`; do not treat them as interchangeable.
- **Requester identity:** supply `requesterMemberStateCode` and `requesterNumber` when official audit proof is required. VIES can return a consultation number in `requestIdentifier`; store it with the invoice rather than keeping only `valid: true`.

A normalized result should retain fields such as `input`, `fullVatNumber`, `countryCode`, `vatNumber`, `isValid`, `viesStatus`, `companyName`, `address`, `consultationNumber`, `requestDate`, and `serviceUnavailable`.

## 2. Treat national-gateway errors as a separate state

The article identifies throttling as `MS_MAX_CONCURRENT_REQ` and gateway unavailability as `MS_UNAVAILABLE`; neither means the VAT number is invalid. Use controlled concurrency (the article suggests 2–3 parallel requests), exponential backoff, and a distinct unavailable/throttled path while retaining `serviceUnavailable` in the normalized output. Retry only transient failures and preserve the original input for audit.

Before a large billing batch, use the article's `member-state-status` Actor mode to check national-gateway availability; confirm the current EC `check-status` contract before relying on it in production.

## 3. Run the article's third-party Actor example

The article packages normalization, retries, and status checks in an **Apify Actor**; this is a third-party wrapper, not an official European Commission client. If you use it, keep the token in the environment:

```python
from apify_client import ApifyClient
import os

client = ApifyClient(os.environ["APIFY_TOKEN"])
run = client.actor("customary_flatiron/eu-vies-vat-validator-api").call(
    run_input={
        "mode": "validate-vat",
        "vatNumbers": ["IE6388047V", "GR094014201", "IE0000000A"],
        "requesterVatNumber": "YOUR_EU_VAT_NUMBER",
        "maxConcurrency": 2,
    }
)

for row in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(row["fullVatNumber"], "->", row["viesStatus"], "|", row["companyName"])
```

The same Actor can be exposed to Claude or Cursor through `@apify/actors-mcp-server`:

```json
{
  "mcpServers": {
    "apify": {
      "command": "npx",
      "args": [
        "-y",
        "@apify/actors-mcp-server",
        "--actors",
        "customary_flatiron/eu-vies-vat-validator-api"
      ],
      "env": {
        "APIFY_TOKEN": "YOUR_APIFY_TOKEN"
      }
    }
  }
}
```

For a direct integration, implement the same normalization, retry, and audit-proof rules against the official endpoint instead of relying on the wrapper.

Verification note (2026-12-28): the original article confirms the GR→EL, GB/XI, `requestIdentifier`, and national-gateway distinctions. The official VIES web page confirms that GB validation ceased on 2021-01-01 and that XI is used for Northern Ireland. A direct POST to the official REST endpoint with a dummy IE VAT number returned HTTP 200 and `valid: false` with an empty `requestIdentifier`; this confirms reachability only, not production availability, audit-proof behavior, or a valid VAT result. The Apify Actor remains a third-party wrapper.

## References

- [Original DEV.to article](https://dev.to/kanglee24/how-to-bulk-validate-eu-vat-numbers-with-official-audit-proof-gr-el-handling-via-vies-rest-api-4lh)
- [VIES REST check-vat-number endpoint](https://ec.europa.eu/taxation_customs/vies/rest-api/check-vat-number)
- [Article's Apify Actor store page](https://apify.com/customary_flatiron/eu-vies-vat-validator-api)
- [European Commission: VIES on-the-Web](https://ec.europa.eu/taxation_customs/vies/) — GB/XI guidance and current service notices.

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

VIES proxies requests to national tax gateways. A transient throttle or gateway outage must not be converted into “invalid.” Use controlled concurrency (the article suggests 2–3 parallel requests), exponential backoff, and a distinct `MEMBER_STATE_UNAVAILABLE` / `serviceUnavailable` path. Retry only transient failures and preserve the original input for audit.

Before a large billing batch, check the VIES `check-status` capability for member-state availability rather than assuming every national gateway is reachable.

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

## References

- [Original DEV.to article](https://dev.to/kanglee24/how-to-bulk-validate-eu-vat-numbers-with-official-audit-proof-gr-el-handling-via-vies-rest-api-4lh)
- [VIES REST check-vat-number endpoint](https://ec.europa.eu/taxation_customs/vies/rest-api/check-vat-number)
- [Article's Apify Actor store page](https://apify.com/customary_flatiron/eu-vies-vat-validator-api)

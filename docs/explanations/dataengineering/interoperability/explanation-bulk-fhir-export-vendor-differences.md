---
title: 'Bulk FHIR Export: Asynchronous Pipeline and Vendor Differences'
diataxis: Explanation
domain: data-engineering
topic: interoperability
source: DEV.to Tech News
source_url: https://dev.to/nirmitee/bulk-fhir-export-how-epic-oracle-and-athena-differ-3b48
date: '2026-12-29'
keywords:
- knowledge-base
- interoperability
- data-engineering
- explanations
---
# Bulk FHIR Export: Asynchronous Pipeline and Vendor Differences

Bulk FHIR export is a batch mechanism for moving large FHIR datasets, not a real-time synchronization protocol. A backend client obtains a short-lived SMART Backend Services token, kicks off an export for a `Group`, polls a status URL with backoff, receives a manifest, and downloads the output files.

![Asynchronous Bulk FHIR Export](fhir-bulk-export-flow.svg)

## Protocol details that affect implementation

The HL7 Bulk Data Access IG v4.0.0 defines these Group endpoints:

```text
POST [fhir base]/Group/[id]/$export
```

Version 4.0.0 uses HTTP POST for kick-off; it does not support GET kick-off requests. Clients are encouraged to send `Prefer: respond-async`. The completion manifest points to output files and can also identify error files and deleted resources.

When SMART Backend Services authorization is used, status and delete requests receive the same protection as kick-off. Output-file requests for a manifest with `requiresAccessToken=true` must use the same scopes as the original export; a different scope set must be rejected with HTTP 403. SMART Backend Services recommends short-lived tokens with `expires_in` no greater than **300 seconds**.

For incremental loads, use `_since` only where the implementation supports it and store the server's timestamp from a completed export. Expect overlap and re-sent records. Bulk export remains appropriate for backfills and scheduled cohort refreshes; use ADT feeds for near-real-time admission events, subscriptions for supported change reactions, or per-patient queries for immediate individual access.

## Vendor differences reported by the source article

These are vendor-specific claims from the article, not universally guaranteed by HL7; confirm them against current vendor documentation before implementation.

| Vendor | Reported export capabilities and limits |
| --- | --- |
| Epic | Group export only; no `_since`; default one run per group per client every 24 hours; results deleted after 14 days. |
| Oracle Health | Group export plus Patient export for up to 20,000 patient IDs; supports `_since`; files retained for 30 days. |
| athenahealth | One practice-wide Group; supports `_since`; no Bulk export in the public sandbox; files retained up to 30 days; positioned for initial loads and monthly syncs. |

Group provisioning can become the critical path: Epic and Oracle Health commonly require the health system to define and authorize the cohort. Treat that as a customer-calendar dependency rather than an API-only task.

## Landing the data safely

Treat each export as an immutable drop. A practical lakehouse layout is Bronze for raw files and export metadata, Silver for deduplicated resource tables, Gold for cohort and analytics products, and Quarantine for unreadable or failed records with per-run reconciliation. Preserve raw JSON because vendor extensions can change.

## References

- [Original article: Bulk FHIR Export comparison](https://dev.to/nirmitee/bulk-fhir-export-how-epic-oracle-and-athena-differ-3b48)
- [HL7 FHIR Bulk Data Access IG v4.0.0](https://hl7.org/fhir/uv/bulkdata/)
- [HL7 Bulk Export operation](https://hl7.org/fhir/uv/bulkdata/en/export.html)
- [SMART Backend Services authorization](https://hl7.org/fhir/smart-app-launch/backend-services.html)
- [Related: semantic data contracts](../../../how-to/dataengineering/datacontracts/howto-semantic-data-contracts.md)

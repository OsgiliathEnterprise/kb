---
title: How to Preflight Received XRechnung and ZUGFeRD Invoices
diataxis: How-to Guide
domain: software-development
topic: e-invoicing
source: DEV.to Tech News
source_url: https://dev.to/ongyeollab/d-3-to-germanys-e-invoice-mandate-receiving-xrechnung-and-zugferd-25-checks-a-leitweg-id-check-g78
date: 2026-12-28
keywords:
- knowledge-base
- e-invoicing
- software-development
- how-to
---
# How to Preflight Received XRechnung and ZUGFeRD Invoices

A receiving pipeline should validate the XML and its business rules before booking an invoice. The source article proposes a 25-check workflow, including a Leitweg-ID check and an archive stamp. Those legal requirements should be checked against the current official rulebook; this note describes engineering controls, not legal advice.

## Procedure

1. **Parse and validate the document.** Read the received XML, check its namespace/schema, and run the applicable XRechnung/ZUGFeRD/Peppol Schematron rules. Keep the validator version and result with the invoice.
2. **Check identifiers and parties.** Inspect the invoice number and the relevant sender/recipient identifiers, including BT-10, BT-48, and BT-55 where applicable. Validate a Leitweg-ID only with the current official specification or validator; do not invent a checksum from a blog example.
3. **Recompute money in integer cents.** Group amounts by VAT category and rate, round at the required level, and derive the totals chain rather than independently recomputing each total. The existing EN 16931 note covers the detailed BR-CO rules.
4. **Detect duplicates and anomalies.** Compare invoice IDs and exact received-byte SHA-256 hashes for audit; use a separate semantic duplicate check if equivalent XML must be detected. A hash of raw XML does not canonicalize formatting or namespace differences.
5. **Archive the evidence.** Preserve the original XML, validator output, hashes, timestamps, and retention metadata according to the applicable policy.

A small standard-library example for the money/hash primitives is:

```python
from decimal import Decimal, ROUND_HALF_UP
import hashlib


def cents(amount: str) -> int:
    # Example only: choose the rounding mode required by the rule being implemented.
    return int((Decimal(amount) * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


assert cents("19.99") == 1999
assert sha256(b"invoice") == hashlib.sha256(b"invoice").hexdigest()
```

Do not treat a browser viewer's arithmetic preflight as a complete Schematron validation.

[Excalidraw diagram: receive, validate, reconcile, archive](howto-receiving-xrechnung-zugferd-preflight.svg)

## Related notes

- [EN 16931 VAT rounding and total checks](howto-en-16931-vat-rounding-and-total-checks.md)

## References

- [D-3 to Germany's e-invoice mandate: receiving XRechnung and ZUGFeRD (DEV.to, original article)](https://dev.to/ongyeollab/d-3-to-germanys-e-invoice-mandate-receiving-xrechnung-and-zugferd-25-checks-a-leitweg-id-check-g78)
- [Peppol BIS Billing 3.0 rules: BR-CO-17](https://docs.peppol.eu/poacc/billing/3.0/rules/ubl-tc434/BR-CO-17/)
- [Existing KB note: EN 16931 VAT rounding and total checks](howto-en-16931-vat-rounding-and-total-checks.md)

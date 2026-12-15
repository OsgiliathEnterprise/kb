---
title: Deterministic Arithmetic Verification of OCR-Extracted Invoice Tables with
  Decimal
diataxis: Example
domain: programming
topic: python
source: DEV.to Tech News
source_url: https://dev.to/p_k_217/why-ocr-fails-silently-on-invoice-tables-and-a-zero-dependency-decimal-verifier-in-python-1n8p
date: 2026-12-15
keywords:
- knowledge-base
- python
- programming
- examples
---
# Deterministic Arithmetic Verification of OCR-Extracted Invoice Tables with Decimal

The worst OCR failure mode on financial tables is not broken borders — it is the **silent numeric error**: a faint decimal dot dropped on a 200 dpi scan turns `9.13` into `913`, and a clean-looking spreadsheet comes back with zero warnings. Re-reading the same scan at a second resolution does not reliably catch it (the same engine repeats its own mistake). The fix: treat **extraction and verification as two separate steps**, and verify with the redundant arithmetic already present in the document.

## The verification equations

Financial tables carry internal structure you can check deterministically after extraction:

1. **Line arithmetic:** `quantity * unit_price` (± discounts) `== line_total`
2. **Section subtotals:** sum of `line_total` per section `== subtotal`
3. **Column sum:** sum of all `line_total` `== net_total`
4. **Tax breakdown:** `tax_base * (rate/100) == tax_amount`, `sum(tax_base) == net_total`, `sum(tax_amount) == total_tax`
5. **Grand total:** `net_total + total_tax == gross_total`

Tracking which equations confirm or contradict each cell isolates outliers: if OCR reads `9.13` as `913` while `line_total` and `net_total` are accurate, **only that line fails** `1 * 913 != 9.13` while every other row and all totals are `CONFIRMED` via the column sum. A human inspects flagged cells instead of 50 rows.

**Never use `float` for this** — binary floating point creates false mismatches and masks real 1-cent differences. Use `decimal.Decimal` strictly, reject `float`/`bool` inputs with `TypeError`, round explicitly (`ROUND_HALF_UP`), pick an exact tolerance (`0.01`, or `0.00` for zero slack).

## Concrete usage: `invoice-arithmetic-check`

Zero-dependency Python 3.10+ library + CLI, MIT licensed: `pip install invoice-arithmetic-check` ([PyPI](https://pypi.org/project/invoice-arithmetic-check/), [GitHub](https://github.com/pmultkor/invoice-arithmetic-check)). Parses US (`1,234.56`), European (`1.234,56`, `€ 516,00`), Swiss (`CHF 1'234.50`), signed/parenthesized and percentage formats strictly into `Decimal`; classifies every numeric cell `CONFIRMED` / `MISMATCH` / `UNCHECKED`.

### CLI on the `9.13 → 913` bug

```bash
invoice-arithmetic-check examples/ocr_decimal_bug.json
```

```text
Invoice: INV-2026-0108 (EUR)
Result: MISMATCH (7/8 checks passed, 1 failed; tolerance 0.01)

Equations:
  [PASS] line[0]         4 * 129.00 == 516.00 (delta 0.00)
  [PASS] line[1]         23 * 3.80 == 87.40 (delta 0.00)
  [FAIL] line[2]         1 * 913 == 9.13 (expected 913.00, actual 9.13, delta -903.87)
  [PASS] column_sum      516.00 + 87.40 + 9.13 == 612.53 (delta 0.00)
  [PASS] tax[0]          612.53 * 19% == 116.38 (delta 0.00)
  [PASS] grand_total     612.53 + 116.38 == 728.91 (delta 0.00)

Cells (12 CONFIRMED, 3 MISMATCH, 0 UNCHECKED):
  MISMATCH   line[2].unit_price  913     [failed_in: line[2]]
  MISMATCH   line[2].line_total  9.13    [confirmed_by: column_sum; failed_in: line[2]]
```

Exit codes are pipeline-friendly: `0` all checks pass, `1` mismatch, `2` invalid input; `--format json` and `--tolerance 0.00` for CI/ETL.

### Python API

```python
from decimal import Decimal
from invoice_arithmetic_check import (
    CellStatus, InvoiceTable, LineItem, TaxBreakdown,
    check_invoice, parse_decimal,
)

table = InvoiceTable(
    lines=(
        LineItem(quantity=parse_decimal("4"),
                 unit_price=parse_decimal("€ 129,00"),
                 line_total=parse_decimal("€ 516,00")),
        LineItem(quantity=Decimal("1"),
                 unit_price=Decimal("913"),      # OCR dropped the dot
                 line_total=Decimal("9.13")),
    ),
    net_total=Decimal("525.13"),
    tax_breakdown=(TaxBreakdown(rate=parse_decimal("19%"),
                                tax_base=Decimal("525.13"),
                                tax_amount=Decimal("99.77")),),
    total_tax=Decimal("99.77"),
    gross_total=Decimal("624.90"),
)

report = check_invoice(table, tolerance=Decimal("0.01"))
assert not report.ok
assert report.cell("line[1].unit_price").status is CellStatus.MISMATCH
assert report.cell("net_total").status is CellStatus.CONFIRMED
```

## What arithmetic verification cannot catch

- **Typos in the printed original** — it proves internal consistency, not that the vendor billed the contract price.
- **Compensating errors** — two values off by equal and opposite amounts still balance.
- **Standalone numbers with no equations** — dates, invoice IDs stay `UNCHECKED` unless another method (PDF text layer, multi-pass OCR) vouches for them.

## References

- [Why OCR Fails Silently on Invoice Tables (and a Zero-Dependency Decimal Verifier in Python) — DEV.to](https://dev.to/p_k_217/why-ocr-fails-silently-on-invoice-tables-and-a-zero-dependency-decimal-verifier-in-python-1n8p) (original article)
- [invoice-arithmetic-check on PyPI](https://pypi.org/project/invoice-arithmetic-check/)
- [invoice-arithmetic-check on GitHub](https://github.com/pmultkor/invoice-arithmetic-check)

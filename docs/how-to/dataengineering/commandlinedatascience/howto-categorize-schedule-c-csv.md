---
title: Categorize a bank CSV into 2026 Schedule C lines with an ordered rules file
diataxis: How-to Guide
domain: data-engineering
topic: CommandLine-DataScience
source: HackerNews
source_url: https://github.com/CARSONBOO/2026-schedule-c-csv-categorizer
date: '2026-12-27'
keywords:
- knowledge-base
- CommandLine-DataScience
- data-engineering
- how-to
---
# Categorize a bank CSV into 2026 Schedule C lines with an ordered rules file

The repository provides a small standard-library Python script that categorizes bank, card, PayPal, Stripe, or Square CSV exports locally. It writes a categorized CSV containing the category, Schedule C line, and matched rule. Uncertain rows are marked `Needs Review` rather than silently assigned.

> This is an organizing aid, not tax, legal, or accounting advice. Confirm categories with a qualified tax preparer.

## Quick start

```bash
python3 schedule_c_categorizer.py sample_bank_export.csv
python3 schedule_c_categorizer.py my_bank_export.csv --out categorized.csv
```

The first command uses the repository's fictional 16-row sample. The second processes a real export and writes `categorized.csv`.

## Input and rules

The script looks for common column names:

- date: `Date` or `Posting Date`
- description: `Description`, `Memo`, or `Payee`
- amount: one signed `Amount` column, or separate `Debit`/`Credit` or `Money Out`/`Money In` columns

Rules are checked from top to bottom, and the first matching keyword wins. Put specific phrases before general ones. A custom rules file has these columns:

```text
keyword,category,schedule_c_line
```

Pass it with:

```bash
python3 schedule_c_categorizer.py my_bank_export.csv --rules my_rules.csv --out categorized.csv
```

## Mapping details worth checking

- Vehicle loan interest is Line 16b for 2026; other business interest is Line 16c. Do not reuse last year's mapping blindly.
- Platform and payment fees belong with commissions and fees (Line 10), not with “other expenses.”
- Bank and account fees are Part V other expenses, reported through Line 27b in the repository's mapping.
- Transfers between your own accounts are not expenses; categorize the underlying card purchases instead.
- Marketplace deposits are net of platform fees; use gross sales and fees from the platform statement for analysis.

The sample run reports rows processed, money in/out, category totals, and the number of `Needs Review` rows. Use those counts as a reconciliation check before reviewing the output.

![Schedule C CSV categorizer flow](schedule-c-categorizer-flow.svg)

## References

- [2026 Schedule C CSV Categorizer repository and README](https://github.com/CARSONBOO/2026-schedule-c-csv-categorizer)

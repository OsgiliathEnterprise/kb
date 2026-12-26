---
title: Clean a messy CSV with pandas without losing the original
diataxis: How-to Guide
domain: data-engineering
topic: Data-Quality
source: DEV.to Tech News
source_url: https://dev.to/jqfhedwcumzi/5-csv-cleaning-scripts-in-python-fix-messy-data-in-minutes-27jg
date: '2026-12-26'
keywords:
- knowledge-base
- Data-Quality
- data-engineering
- how-to
---
# Clean a messy CSV with pandas without losing the original

Use a small, reusable cleaning function for whitespace, duplicate rows, empty rows, mixed date formats, numbers stored as text, and missing values. Keep the source file unchanged and write the result to a new file.

## Procedure

1. Install pandas and load every column as text. This prevents pandas from guessing types before you have inspected the data:

   ```bash
   pip install pandas
   ```

   ```python
   import pandas as pd

   df = pd.read_csv("input.csv", dtype=str, keep_default_na=False)
   ```

2. Normalize headers and cell whitespace. The example below expects `created_at`, `amount`, and `status` columns; it fails early if one is missing.
3. Replace empty strings with missing values, remove fully empty rows and exact duplicates, and reset the index.
4. Parse dates with `errors="coerce"` and `format="mixed"` so different valid formats can coexist. Inspect values that become missing rather than silently accepting them.
5. Remove currency symbols and thousands separators before converting amounts to numeric values.
6. Fill a missing status only when `unknown` is meaningful; otherwise leave it missing and review the report.

A complete version of the procedure is:

```python
import pandas as pd

REQUIRED_COLUMNS = {"created_at", "amount", "status"}


def clean_csv(src: str, dst: str) -> pd.DataFrame:
    df = pd.read_csv(src, dtype=str, keep_default_na=False)
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
    missing = REQUIRED_COLUMNS.difference(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    for col in df.columns:
        df[col] = df[col].astype(str).str.strip()
    df = (
        df.replace("", pd.NA)
        .dropna(how="all")
        .drop_duplicates()
        .reset_index(drop=True)
    )

    df["created_at"] = pd.to_datetime(
        df["created_at"], errors="coerce", format="mixed"
    ).dt.strftime("%Y-%m-%d")
    df["amount"] = (
        df["amount"]
        .str.replace(r"[$,]", "", regex=True)
        .pipe(pd.to_numeric, errors="coerce")
    )
    df["status"] = df["status"].fillna("unknown")

    missing_report = df.isna().sum()
    print(missing_report[missing_report > 0])
    df.to_csv(dst, index=False)
    print(f"Wrote {len(df)} rows to {dst}")
    return df


clean_csv("input.csv", "clean.csv")
```

## Verification

The function was executed with pandas 3.1.2 against a fixture containing messy headers, a duplicate row, an empty row, `$1,200.50`, an invalid date, a valid ISO date, and missing statuses. The test produced three cleaned rows, converted the amount to `1200.5`, normalized the valid dates, and reported the invalid date as missing. Assertions for those outcomes passed.

For large files, add a chunked reader and define how duplicates and missing-value reports are handled across chunks. Do not use the example's generic fill rule for columns where a missing value has a different meaning. Pandas also warns that `format="mixed"` infers each element separately and can be risky for ambiguous dates; use an explicit `dayfirst`/`yearfirst` policy when date order matters.

## References

- [DEV.to: 5 CSV Cleaning Scripts in Python — original RSS article](https://dev.to/jqfhedwcumzi/5-csv-cleaning-scripts-in-python-fix-messy-data-in-minutes-27jg)
- [pandas `to_datetime` documentation](https://pandas.pydata.org/docs/reference/api/pandas.to_datetime.html)
- [pandas time-series and date-parsing guide](https://pandas.pydata.org/pandas-docs/stable/user_guide/timeseries.html)

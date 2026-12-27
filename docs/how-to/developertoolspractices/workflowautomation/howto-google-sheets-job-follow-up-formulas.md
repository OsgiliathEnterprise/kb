---
title: Build a Google Sheets Job Follow-up Tracker
diataxis: How-to Guide
domain: developer-tools-practices
topic: workflow-automation
source: DEV.to Tech News
source_url: https://dev.to/pawfer/free-job-application-tracker-template-for-google-sheets-that-tells-you-who-to-follow-up-with-2am6
date: '2026-12-26'
keywords:
- knowledge-base
- workflow-automation
- developer-tools-practices
- how-to
---
# Build a Google Sheets Job Follow-up Tracker

The source article provides a spreadsheet-only workflow with nine columns, follow-up dates, overdue highlighting, and funnel statistics.

## 1. Create the Jobs tab

Create a tab named `Jobs` and paste this into `A1`:

```text
=SPLIT("Company,Role,Link,Applied on,Stage reached,Status,Last contact,Follow up on,Notes", ",")
```

This creates headers from A through I. Keep both `Stage reached` and `Status`: the first records progress through HR screen, interview, final, or offer; the second records whether the application is open or closed. Use **Data → Data validation** for dropdowns on those two columns.

## 2. Calculate follow-up dates

Paste this into `H2` and drag it down:

```text
=IF(OR(D2="", F2="Closed"), "", MAX(D2, G2) + 7)
```

It uses the later of the application date and last contact, then adds seven days. If the result appears as a serial number such as `46380`, choose **Format → Number → Date**.

## 3. Highlight overdue rows

Select `A2:I500`, open **Format → Conditional formatting**, choose **Custom formula is**, and enter:

```text
=AND($H2<>"", $H2<=TODAY())
```

## 4. Add funnel statistics

Create a second tab named `Stats` with labels in column A and these formulas in column B:

```text
Applications:   =COUNT(Jobs!D2:D500)
Got a reply:    =SUMPRODUCT(COUNTIF(Jobs!E2:E500, {"HR screen","Interview","Final","Offer"}))
Interviews:     =SUMPRODUCT(COUNTIF(Jobs!E2:E500, {"Interview","Final","Offer"}))
Offers:         =COUNTIF(Jobs!E2:E500, "Offer")
```

If formulas fail because of locale settings, replace argument separators with semicolons as appropriate for the sheet's locale.

## 5. Run the routine

- Daily: contact highlighted rows and add new applications.
- After each call: update stage, last contact, and notes.
- Weekly: review the Stats tab and choose one improvement.

The article ends with a promotion for a commercial job-search CRM; that promotional section is not needed to use the spreadsheet workflow.

## Official Sheets checks

- `SPLIT` treats each character in a multi-character delimiter separately by default. Set `split_by_each` to `FALSE` when the delimiter is a string rather than a single character. Its `remove_empty_text` option defaults to `TRUE`, so consecutive delimiters can collapse empty fields; set it to `FALSE` if empty columns must be preserved.
- `MAX` ignores blank cells in references, but text values can produce `#VALUE!`. Validate `Applied on` and `Last contact` as dates before relying on the follow-up formula.
- The overdue rule is suitable for the `Jobs` sheet: `$H2` locks the column while the row remains relative, so the rule evaluates each row in `A2:I500`. Custom conditional-formatting formulas normally reference the same sheet.
- `COUNT(Jobs!D2:D500)` counts numeric date values, not text that merely looks like a date. Use date validation; use `COUNTA` instead only when the intended metric is “nonblank,” not “valid numeric date.”
- `COUNTIF` is case-insensitive and accepts one criterion per call. The `SUMPRODUCT(COUNTIF(..., {...}))` pattern sums counts for mutually exclusive stage labels.
- Google's Apps Script quickstart confirms that locales using decimal commas may require semicolon argument separators, as in `=salePrice(100;20%)`.

## References

- [DEV.to RSS article: Google Sheets job application tracker](https://dev.to/pawfer/free-job-application-tracker-template-for-google-sheets-that-tells-you-who-to-follow-up-with-2am6)
- [Google Docs Editors Help: SPLIT function](https://support.google.com/docs/answer/3094136?hl=en)
- [Google Docs Editors Help: MAX function](https://support.google.com/docs/answer/3094013?hl=en)
- [Google Docs Editors Help: conditional formatting rules](https://support.google.com/docs/answer/78413?hl=en)
- [Google Docs Editors Help: COUNTIF function](https://support.google.com/docs/answer/3093480?hl=en)
- [Google Apps Script: custom-function locale example](https://developers.google.com/apps-script/quickstart/custom-functions)

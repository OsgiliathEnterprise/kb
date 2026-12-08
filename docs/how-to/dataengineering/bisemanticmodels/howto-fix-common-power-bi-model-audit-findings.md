---
title: How to Fix the Most Common Power BI Semantic Model Audit Findings
diataxis: How-to Guide
domain: data-engineering
topic: BI-Semantic-Models
source: DEV.to Tech News
source_url: https://dev.to/auditabi/316-power-bi-models-audited-what-breaks-most-279b
date: '2026-12-08'
keywords:
- knowledge-base
- BI-Semantic-Models
- data-engineering
- how-to
---
# How to Fix the Most Common Power BI Semantic Model Audit Findings

Based on a December 2026 static audit of **316 public Power BI (PBIP format) semantic models** from GitHub. 60% had at least one medium-severity finding — one that **can change a number or break a refresh**. Treat the figures as "what publishers of portfolio/demo models get wrong", not a production benchmark.

## What breaks most (counted once per model)

| Issue | Models | Share |
| --- | --- | --- |
| Text converted to number/date **without a culture** | 106 | 34% |
| **Auto date/time** left on | 85 | 27% |
| Files read from a **local drive** path | 58 | 18% |
| Bi-directional relationship filtering | 30 | 9% |
| `FILTER` over a whole table inside `CALCULATE` | 30 | 9% |
| Time intelligence without a **marked date table** | 21 | 7% |
| Fact table on the "one" side of a relationship | 16 | 5% |
| Many-to-many relationship | 8 | 3% |

Distribution: 40% of models had zero medium findings; of the 190 with ≥1, 122 had ≥2. Larger models fare **worse**: 74% of models with ≥50 measures have at least one issue (vs ~56–59% for smaller ones).

## Fix 1 — Convert text with an explicit culture

`Table.TransformColumnTypes` uses the locale of the machine that runs the refresh unless you pass a culture. The model then refreshes fine on the author's machine but fails on the Power BI service, or silently reads `03/04` as the wrong day/month under a different locale. Pass the culture the source was written in as the third argument:

```powerquery
Typed = Table.TransformColumnTypes(
    Source,
    {{"Order Date", type date}, {"Amount", type number}},
    "en-US"
)
```

## Fix 2 — Turn off Auto date/time, build one date table

With Auto date/time on, Power BI Desktop creates a **hidden calendar table per date column**, inflating model size and extending refresh time. Steps:

1. Turn the option off: **Options → Current File → Data Load → Auto date/time**.
2. Build one explicit date table.
3. **Mark it as a date table** and relate it to every fact table.
4. Repoint visuals that used the hidden tables to the new date table.

## Fix 3 — Never read files from `C:\Users\...`

A query reading a local path works in Desktop and fails in the Power BI service (no gateway on that machine, or gateway cannot reach it). Put files in **SharePoint/OneDrive** and read them from there — or at minimum hold the folder path in a single Power Query parameter so moving files means changing one value, not every query.

## Fix 4 — Star-schema hygiene for relationships

- Avoid **bi-directional filtering** (ambiguity + performance); enforce one-direction cross-filter from dimension to fact.
- A fact table must never sit on the **"one" side** of a relationship (5% of models).
- Avoid **many-to-many** relationships; bridge instead.
- Time-intelligence DAX requires a **marked date table** — otherwise results depend on hidden Auto date/time tables.
- Avoid `FILTER(AllTheRows, ...)` inside `CALCULATE` — it iterates whole tables; filter columns instead.

## Audit checklist (derived from the study's medium rules)

- [ ] Every `Table.TransformColumnTypes`/conversion step names a culture
- [ ] Auto date/time off; exactly one marked date table
- [ ] No local-drive paths; folder in a parameter, cloud sources preferred
- [ ] All relationships single-direction, dimension on the "one" side
- [ ] No many-to-many relationships
- [ ] No whole-table `FILTER` inside `CALCULATE`
- [ ] All time-intelligence measures use the marked date table

## References

- Original study: [316 Power BI models audited: what breaks most (DEV.to)](https://dev.to/auditabi/316-power-bi-models-audited-what-breaks-most-279b)
- Study home: [auditabi.com public Power BI models study](https://auditabi.com/guides/public-power-bi-models-study)
- Microsoft: [Table.TransformColumnTypes](https://learn.microsoft.com/en-us/powerquery-m/table-transformcolumntypes)
- Microsoft: [Auto date/time guidance in Power BI Desktop](https://learn.microsoft.com/en-us/power-bi/guidance/auto-date-time)
- Microsoft: [Design guidance for date tables](https://learn.microsoft.com/en-us/power-bi/guidance/model-date-tables)
- Microsoft: [Data refresh in Power BI](https://learn.microsoft.com/en-us/power-bi/connect-data/refresh-data)

---
title: Detect Literal-SQL Fragmentation in Oracle AWR and ASH
diataxis: How-to Guide
domain: backend-engineering
topic: database-operations
source: DEV.to Tech News
source_url: https://dev.to/der_dba/i-asked-ai-to-read-my-awr-report-it-found-sql-the-report-was-hiding-2344
date: 2026-12-31
keywords:
- knowledge-base
- database-operations
- backend-engineering
- how-to
---
# Detect Literal-SQL Fragmentation in Oracle AWR and ASH

A query built by concatenating literals can appear as many different `SQL_ID` values even when the application executes the same logical statement repeatedly. A top-SQL report can therefore hide the real cost. Group ASH rows by `FORCE_MATCHING_SIGNATURE` to look for this pattern.

## Procedure

1. **Choose a deliberate snapshot window.** Check whether automatic snapshots have created a shorter interval than expected. A manual snapshot is not necessarily the best start or end of the analysis window.

2. **Look for many statement IDs sharing one signature:**

   ```sql
   SELECT h.module,
          h.force_matching_signature,
          COUNT(DISTINCT h.sql_id) AS distinct_sql_ids,
          MIN(h.sql_id) AS sample_sql_id
     FROM awr_pdb_active_sess_history h
    WHERE h.snap_id = :snapshot_id
      AND h.dbid = SYS_CONTEXT('USERENV', 'CON_DBID')
      AND h.force_matching_signature <> 0
    GROUP BY h.module, h.force_matching_signature
   HAVING COUNT(DISTINCT h.sql_id) > 5
    ORDER BY distinct_sql_ids DESC;
   ```

   A large `distinct_sql_ids` count for one module and signature is a strong candidate for literal SQL rather than bind variables. Confirm by inspecting the sample statement text.

3. **Correlate with waits and ADDM.** Use `V$SESSION`, ASH, and ADDM to distinguish CPU consumption, row-lock waits, and I/O. Do not assume that the largest top-SQL entry is the only important statement.

4. **Fix the application query with bind variables**, then repeat the same measurement window and compare the results.

## Lab evidence and limitations

The companion lab repository reports that literal-SQL copies were hidden from the top-SQL list, with one query shape spread across roughly 105 SQL IDs and about 2 IDs after the fixes. It also records AI-generated query errors and says a fresh-clone rerun was still pending. Treat those results as lab evidence, not a production benchmark. The repository states that AWR, ASH, and ADDM are included in Oracle Database Free but are an extra-cost Diagnostics Pack option on Enterprise Edition.

## Safety and licensing

- AWR, ASH, and ADDM are part of Oracle's Diagnostics Pack; check the applicable license before querying their views in production.
- Use a least-privilege monitoring account for analysis and a separate approved connection for changes.
- Treat AI-generated SQL and DDL as untrusted proposals: inspect them, verify their effects with queries, and request rollback statements before approval.

## References

- [DEV.to article — AI analysis of an Oracle AWR lab incident](https://dev.to/der_dba/i-asked-ai-to-read-my-awr-report-it-found-sql-the-report-was-hiding-2344)
- [Original DBA AI Lab article](https://www.dba-ai-lab.com/2026/12/i-asked-ai-to-read-my-awr-report-it.html)
- [Companion lab repository](https://github.com/dba-ai-lab/dba-ai-lab/tree/main/experiments/oracle-awr-analysis)

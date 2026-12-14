---
title: 'Handle Postgres Orphan Queries: Client Timeouts Do Not Stop the Server'
diataxis: How-to Guide
domain: programming
topic: databases
source: DEV.to Tech News
source_url: https://dev.to/dudko-dev/your-client-timed-out-postgres-kept-going-querytimeout-statementtimeout-and-dead-clients-e9h
date: 2026-12-14
keywords:
- knowledge-base
- databases
- programming
- how-to
---
# Handle Postgres Orphan Queries: Client Timeouts Do Not Stop the Server

## The problem

A client-side timeout (`query_timeout` in node-postgres, an HTTP timeout, a promise race) only stops the **waiting**. The server keeps running the query, holding locks. Measured on PostgreSQL 18.7 and 16.15 (same results on both): a SIGKILLed client's query stayed `active` in `pg_stat_activity` until the query finished naturally — a 10 s `pg_sleep` (and a 12 s CPU-bound `count(*)`, so `pg_sleep` is not special) kept running to the end.

Root cause: a backend executing a query is not reading the client socket. Per the docs for `client_connection_check_interval` (default `0` = no checks), the server detects connection loss "only at the next interaction with the socket". A client-side timeout does not even close the socket.

## Measured behaviour (10 cases, psql + node-postgres 8.23.1 / Node 22)

| Case | Client sees | Backend afterwards |
|---|---|---|
| `SET statement_timeout='2s'; SELECT pg_sleep(10)` | error after 2.0 s | gone |
| psql Ctrl-C | cancel request on separate connection | gone by 2 s |
| psql SIGKILLed, default settings | nothing | **still `active` at 3 s and 8 s**, gone at 12 s |
| Same with `client_connection_check_interval = 1s` | nothing | gone by 3 s |
| node-pg `query_timeout: 2000` | `Query read timeout` at 2 s | **still `active`** |
| node-pg `statement_timeout: 2000` | `57014 canceling statement` at 2 s | `idle` at 3 s |

Two traps:

1. **Pool poisoning:** after `query_timeout` fires, the connection is still busy with the abandoned query. The next `SELECT 1` on that client times out too (another 2 s), and a pooled client released after the error hands a busy connection to the next caller.
2. **A killed client can still commit.** `BEGIN; UPDATE …; SELECT pg_sleep(10); COMMIT;` sent as **one string** (simple query) reaches the server already containing the `COMMIT`: the killed client's transaction commits (`v = 1`). Sent **statement by statement**, the `COMMIT` never left the client and the transaction rolls back (`v = 0`). If your crash-recovery assumption is "the client died, so nothing happened", make writes idempotent or verify after reconnect.

## Procedure

1. **Put the limit on the server** — `statement_timeout` is the setting that actually stops work:
   ```sql
   ALTER ROLE app SET statement_timeout = '5s';   -- per role (avoid postgresql.conf: it would hit migrations and pg_dump too)
   ```
   Set it per role, per database, or per session from the driver. It applies to each statement separately, including each statement of a multi-statement string (PG 13+).
2. **Make `query_timeout` slightly longer than `statement_timeout`** so the client-side timer only fires when the server couldn't answer at all (the pg-promise/Stack Overflow rule; the measurements back it).
3. **Detect dead clients quickly:** `client_connection_check_interval = '1s'` (PG 14+) — the server probes the socket during long queries.
4. **Bound transactions:** `idle_in_transaction_session_timeout` for sessions parked mid-transaction; `transaction_timeout` (PG 17+) caps the whole transaction.
5. **Find and kill existing orphans:**
   ```sql
   SELECT pid, usename, application_name, state,
          now() - query_start AS running_for, left(query, 80) AS query
   FROM pg_stat_activity
   WHERE state = 'active' AND pid <> pg_backend_pid()
   ORDER BY query_start;

   SELECT pg_cancel_backend(12345);     -- stops the query, session stays
   SELECT pg_terminate_backend(12345);  -- ends session, rolls back its transaction
   ```
   Members of the backend's role or holders of `pg_signal_backend` may signal without being superuser. Cancel first; terminate only when the session itself must go.
6. **Send transactions statement by statement** (`BEGIN`, each statement, `COMMIT` as separate calls) when a crash mid-way must mean "not committed".

## Why it matters in production

The measured row lock was held for the full 10 s by a client that no longer existed — lock holding, not CPU, is the real cost of orphans. Loopback tests understate the problem: real networks (NAT state drops, cables) make silent connection death worse.

## References

- Original measurement article with scripts and raw results: [Your client timed out, Postgres kept going](https://dev.to/dudko-dev/your-client-timed-out-postgres-kept-going-querytimeout-statementtimeout-and-dead-clients-e9h)
- PostgreSQL docs, [client_connection_check_interval](https://www.postgresql.org/docs/current/runtime-config-connection.html#GUC-CLIENT-CONNECTION-CHECK-INTERVAL)
- PostgreSQL docs, [statement_timeout](https://www.postgresql.org/docs/current/runtime-config-client.html#GUC-STATEMENT-TIMEOUT) and [transaction_timeout](https://www.postgresql.org/docs/current/runtime-config-client.html#GUC-TRANSACTION-TIMEOUT)
- PostgreSQL docs, [multiple statements in a simple query](https://www.postgresql.org/docs/current/protocol-flow.html#PROTOCOL-FLOW-MULTI-STATEMENT)
- [Signalling functions](https://www.postgresql.org/docs/current/functions-admin.html#FUNCTIONS-ADMIN-SIGNAL) (pg_cancel_backend / pg_terminate_backend)

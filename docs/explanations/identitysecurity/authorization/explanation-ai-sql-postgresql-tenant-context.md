---
title: Constraining AI-Generated SQL With PostgreSQL AST Validation, RLS, and Protected
  Tenant Context
diataxis: Explanation
domain: identity-security
topic: authorization
source: DZone AI/ML
source_url: https://feeds.dzone.com/link/23558/17576515/postgresql-ai-sql-security
date: '2026-12-25'
keywords:
- knowledge-base
- authorization
- identity-security
- explanations
---
# Constraining AI-Generated SQL With PostgreSQL AST Validation, RLS, and Protected Tenant Context

The source article describes an **experimental** PostgreSQL 17 C-extension design for AI-generated SQL. It combines a narrow SQL grammar, a protected tenant-setting mechanism, row-level security (RLS), and privilege-reduced execution. It is an investigation of enforcement boundaries, not a production-ready SQL sandbox.

## Trust boundary

A trusted backend authenticates the user and establishes the tenant. The LLM supplies SQL text, but must not decide the tenant or database privileges. Prompting the model to add `WHERE tenant_id = ...` is not an authorization control: predicates can be omitted, aliases and subqueries can change meaning, and prompt injection can alter the request.

The design assumes correct application authentication. A compromised backend or broken identity propagation is outside its threat model.

## Layer 1: enforce row visibility with RLS

```sql
ALTER TABLE orders ENABLE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation
ON orders FOR SELECT
USING (tenant_id = current_setting('app.tenant_id', true));
```

RLS makes row visibility independent of whether the generated query includes a tenant predicate. A generated `WHERE tenant_id = 'bob'` cannot expand Alice's permitted row set under Alice's transaction context.

RLS is not sufficient by itself. Table owners and roles with `BYPASSRLS` can bypass ordinary policy enforcement, and the executing role still needs appropriate object privileges.

## Layer 2: protect the tenant setting

A custom GUC such as `app.tenant_id` is mutable by any role allowed to set it. If untrusted SQL can run `SET LOCAL app.tenant_id = 'bob'` or call `set_config()`, RLS will enforce the attacker-selected value.

The article's C extension registers the parameter with `PGC_SUSET`, then grants setting authority only to a trusted role:

```c
static char *tenant_id = NULL;

void _PG_init(void)
{
    DefineCustomStringVariable(
        "app.tenant_id",
        "Trusted tenant identifier.",
        NULL, &tenant_id, NULL,
        PGC_SUSET, 0,
        NULL, NULL, NULL);
}
```

```sql
GRANT SET ON PARAMETER app.tenant_id TO trusted_context_role;
```

The trusted application must still establish the correct tenant from authenticated identity. Protecting the setting prevents overwrite; it does not authenticate the caller.

## Layer 3: validate the SQL shape with the raw parser

Checking that text starts with `SELECT` is inadequate. The article uses PostgreSQL's raw parser and accepts exactly one `SelectStmt`:

```c
List *statements = raw_parser(sql, RAW_PARSE_DEFAULT);
if (list_length(statements) != 1)
    return false;

RawStmt *raw = (RawStmt *) linitial(statements);
if (!IsA(raw->stmt, SelectStmt))
    return false;
```

Its experimental validator walks nodes such as `SelectStmt`, `RangeVar`, `ResTarget`, `ColumnRef`, `A_Expr`, and `A_Const`. The allowed grammar is intentionally narrow: selected columns from `public.orders`, optionally with one simple equality comparison. It rejects function calls, joins, subqueries, multiple statements, and unsupported structures.

Raw parsing validates syntax shape, not complete semantic resolution. A production validator must also resolve catalog objects, operators, privileges, and resource use.

## Layer 4: execute with reduced privileges

The article invokes validated SQL through SPI:

```c
SPI_connect();
ret = SPI_execute(validated_sql, true, 10);
SPI_finish();
```

SPI is not a separate sandbox. `SECURITY DEFINER` functions can execute with the owner's elevated privileges, while `SECURITY INVOKER` functions use the surrounding effective identity. The article tests dropping effective privileges with `SetUserIdAndSecContext()` before SPI and restoring the previous security context on every path, including errors.

![Diagram 1 — explanation-ai-sql-postgresql-tenant-context](explanation-ai-sql-postgresql-tenant-context-excalidraw-1.svg)

## Tests and remaining gaps

The article's test matrix covers missing tenant predicates, business filters, attempts to select another tenant, `DELETE`, unauthorized tables, function calls, multiple statements, tenant-context overwrite, and connection reuse.

Important production gaps remain:

- RLS controls rows, not every object, function, or side effect.
- A permissive grammar can still permit unsafe or expensive queries; add timeouts and resource limits.
- Connection pooling must scope tenant context to each request's transaction so it cannot leak between tenants.
- Supporting arbitrary SQL requires a substantially larger validator and review process.

## Related notes

- `explanation-postgres-rls-database-enforced-authorization.md` — the broader database-enforced authorization pattern.

## References

- [DZone: When AI Agents Write SQL — Building a Constrained Query Executor Inside PostgreSQL](https://feeds.dzone.com/link/23558/17576515/postgresql-ai-sql-security)
- [PostgreSQL Row Security documentation](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)
- [PostgreSQL Server Programming Interface documentation](https://www.postgresql.org/docs/current/xspi.html)

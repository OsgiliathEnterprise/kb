---
title: 'Serving Any Database to Coding Agents with tobira: One CLI, One Read-Only
  Guard, One MCP Server'
diataxis: How-to Guide
domain: developer-tools-practices
topic: mcp
source: DZone AI/ML
source_url: https://dzone.com/articles/tobira-database-client
date: 2026-12-10
keywords:
- knowledge-base
- mcp
- developer-tools-practices
- how-to
---
# Serving Any Database to Coding Agents with tobira: One CLI, One Read-Only Guard, One MCP Server

Xavier Portilla Edo, DZone (Dec 9 2026). **tobira** (扉, "door") is an MIT-licensed Go binary (tested at v1.4.1, Go 1.26+) that is simultaneously: a CLI (`tobira query`), a terminal UI, an AI assistant (`tobira ask`), an **MCP server** (`tobira mcp`) for Claude Code / Claude Desktop / Cursor / VS Code, and an installable agent skill (`npx skills add xavidop/tobira`) — across **31 database drivers** (SQLite, PostgreSQL+pgvector, MySQL, MariaDB, CockroachDB, SQL Server, Oracle, ClickHouse, BigQuery, Snowflake, Redshift, Vertica, D1, Turso, MongoDB, Firestore, Cosmos DB, Redis, DynamoDB, Cassandra, Neo4j, Elasticsearch, OpenSearch, InfluxDB, Qdrant, Pinecone, Weaviate, Chroma, Milvus, ... plus DuckDB as an external gRPC plugin).

The reason it is interesting for agent work, rather than just a nicer `psql`, is the layering:

![tobira layered architecture](tobira-layered-architecture.svg)

- **One driver contract** (`Driver` → `Conn` with `Query`, `Ping`, `Close`, `Namespaces`, `Collections`, `Describe`); everything else — browsing, editing, explain, transactions, change feeds, vector search, time series — is an *optional capability* interface discovered at runtime (`driver.As[driver.Browser](conn)`). The CLI/TUI/AI/MCP layers are written once against the contract, never per database. Each driver is its own Go module, so the root module imports no database SDK; plugins speak protobuf-over-gRPC in any language.
- **One read-only guard** that query text cannot lift — the property that makes handing a database to a model sane.
- **One history** (`tobira history`), including exactly what each MCP client ran.

## Step 1: Install, seed, and configure (never a literal secret)

```shell
brew install xavidop/tap/tobira        # macOS (also scoop/.deb/.rpm/.apk/tarball)
tobira version                         # tobira 1.4.1
tobira connections add --name shop --driver sqlite --dsn sqlite:./shop.db --read-only
```

Named connections live in `~/.config/tobira/config.yaml`:

```yaml
connections:
  - name: shop
    driver: sqlite
    dsn: sqlite:./shop.db
    read_only: true          # the AI and the agent get THIS one
ai:
  provider: googleai         # googleai, vertexai, anthropic, openai or ollama
  model: gemini-3.8-flash
  api_key: env:GEMINI_API_KEY   # a secret reference, never the key itself
  send_rows: ask             # ask, always or never
```

A literal API key or password in the config is a **load error, not a warning**. Secrets must be `env:NAME`, `file:///path`, `dotenv://.env#KEY` or `keyring:NAME` references, resolved by the mamori library at connect time and held as a `driver.Secret` whose `String`/`Format`/`LogValue`/`MarshalJSON` all print `[redacted]` (only `Reveal()` returns it, and only drivers call that).

Pre-flight check designed for CI (JSON when stdout is not a TTY, non-zero exit on warnings):

```shell
tobira --config config.yaml doctor
# {"section":"permissions","status":"warn","detail":"0644 is group-readable...; run chmod 600 config.yaml"}
```

## Step 2: One query command for scripts and CI

```shell
tobira --config config.yaml query shop "select id, name, country from customers where country='US'" --format json
```

```json
{
  "columns": [{"name": "id", "type": "int"}, {"name": "name", "type": "string"}],
  "rows": [{"id": 2, "name": "Grace Hopper", "country": "US"}],
  "stats": {"rows_affected": -1, "duration_ms": 0, "truncated": false}
}
```

Piped output defaults to typed JSON (`jq` never guesses); also `--format csv|ndjson`, `--output file` (streams any size), `--explain`, `-f -` (statement from stdin), `--timeout`. **Exit codes are identical on every driver** — that uniformity is what makes it scriptable:

| Code | Meaning |
| --- | --- |
| 0 | Success |
| 1 | Usage error (bad flags, unknown connection, bad config) |
| 2 | Connection could not open (unreachable, bad credentials, unresolved secret) |
| 3 | Any other query error (syntax, not found, timeout) |
| 4 | **Read-only violation**, permission denied, or refused by policy |

Errors go to stderr as a single `error: <message>` line, always through the redactor, so a DSN password never lands in a CI log.

## Step 3: Verify the read-only guard before any agent touches it

```shell
tobira --config config.yaml query shop "delete from orders"; echo "exit=$?"
# error: sqlite: query: only SELECT, WITH, VALUES, EXPLAIN and read-only PRAGMA ... : read-only violation
# exit=4

tobira --config config.yaml query shop "select 1; delete from orders"; echo "exit=$?"
# error: multiple statements are not supported yet   # exit=3 — no smuggling writes behind reads
```

The guard is **not a regex in front of the connection**. Each driver declares `CapReadOnly`, and the declaration is a contract: a query sent with `ReadOnly` must fail with `ErrReadOnly` and change nothing, whatever the text says. Enforcement uses the strongest mechanism the database offers, plus a statement allow-list in front:

- **SQLite**: read-only file handle + `PRAGMA query_only=1` re-asserted *before every statement* on the pooled connection (earlier text could have lifted it) + `ATTACH` disabled via `SQLITE_LIMIT_ATTACHED=0`.
- **PostgreSQL**: own `BEGIN READ ONLY` per call, always ends `ROLLBACK` on a fresh context (a cancelled query can never leave a transaction open); `COPY ... TO PROGRAM`, `DO` and `lo_export` refused lexically — with the lexer run under **every string-quoting dialect** Postgres can be configured with.
- **CockroachDB/Redshift**: allow-lists, because `EXPORT`/`BACKUP`/`UNLOAD`/`crdb_internal` reach outside the database without writing to it.
- **Redis**: read allow-list checked against the server's own `COMMAND INFO` flags, so a *renamed* command is still refused.
- **Vector stores**: anything that would ship your data to an external embedding service server-side (Weaviate `nearText`, Milvus `TEXTEMBEDDING`, Qdrant `document` inputs) is refused on the read-only path too.
- **SingleStore** declares **no** guard (no read-only transaction exists) and therefore refuses read-only connections outright rather than pretending — an honesty pattern worth copying in any guard API.

**The guard's documented limit**: it reads statement text and names, so it cannot see inside code that already lives on the server (UDFs, procedures, linked/external tables). A PostgreSQL superuser can still reach server programs. **A least-privilege database role is the real boundary; the guard is the seatbelt.** (Same conclusion as our [[How to Harden MCP Servers for Production]] note: the capability boundary beats any content filter.)

## Step 4: Plain-language queries with `tobira ask`

With the `ai:` section configured, `tobira ask` runs read-only queries itself to answer questions (or just proposes SQL and runs nothing, in default mode), with schema context — on Gemini, Claude, OpenAI, Vertex AI or a local Ollama model.

## Step 5: Expose it to coding agents via MCP

```shell
claude mcp add tobira -- tobira mcp --expose shop
```

Security properties of the MCP surface:

- **Nothing is exposed until you name it.** `tobira mcp` with no `--expose` exits 1 rather than serving everything; a name you did not expose is answered exactly as if it did not exist.
- Advertised tools: `describe`, `explain`, `list_collections`, `list_connections`, `list_namespaces`, `query`, `sample` — plus `similar` when an exposed driver does vector search, and `federate` (one read-only query across several exposed connections) when more than one is exposed. **`execute` does not exist at all** unless a connection is listed in `mcp.allow_writes` (a subset of `expose`), and then there is *no per-call confirmation* — so keep prod out of `allow_writes`.
- `max_rows` defaults to 200 (1–1000); schemas are served without DDL; error text is redacted against the connection's secrets; `mcp.token` (HTTP/Streamable mode) must also be a secret reference.
- **Every MCP call lands in `tobira history --mcp`** — a local SQLite file, mode 0600, last 10,000 entries, credentials masked, with `history clear` and a retention setting.
- Treat tool results as untrusted input: a row can contain text trying to instruct the model. Per the docs, "the only defence that does not depend on the model is what the connection is allowed to do."

Then verify from the agent side: ask Claude Code to delete rows on the `read_only: true` connection and watch it fail with the guard's exit-4 refusal — the same door, the same guard as at your keyboard.

## Architecture takeaway

The vertical-slice → horizontal-layers move is the reusable idea: instead of N clients × &#123;output format, exit codes, secrets handling, read-only semantics, MCP support&#125;, tobira defines one tiny driver contract, one guard contract, one output/exit-code contract, and one secret-reference contract, then writes every front end once against them. Compare with [[MCP Servers Writing Public Content]] and the MCP security-hardening notes in this vault — tobira's "expose-nothing-by-default + capability-declared guard + full audit history" trio is a concrete instantiation of server-side MCP hardening guidance.

## References

- **Original article — Xavier Portilla Edo, DZone (Dec 9 2026)**: https://dzone.com/articles/tobira-database-client
- **tobira on GitHub (MIT)**: https://github.com/xavidop/tobira
- **Documentation site**: https://xavidop.github.io/tobira/docs/
- **Read-only guard, driver by driver (per-driver bypass table)**: https://xavidop.github.io/tobira/docs/security/read-only/
- **MCP server: tools, resources, client setup**: https://xavidop.github.io/tobira/docs/mcp/
- **mamori (secret-reference library)**: https://github.com/xavidop/mamori
- **Model Context Protocol specification**: https://modelcontextprotocol.io/

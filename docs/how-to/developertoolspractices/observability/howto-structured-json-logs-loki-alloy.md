---
title: Ship Single-Line JSON Logs from FastAPI to Grafana Loki via Grafana Alloy
diataxis: How-to Guide
domain: developer-tools-practices
topic: observability
source: DEV.to Tech News
source_url: https://dev.to/_prashantsingh/structured-json-logs-in-grafana-loki-with-grafana-alloy-38c5
date: 2026-12-13
keywords:
- knowledge-base
- observability
- developer-tools-practices
- how-to
---
# Ship Single-Line JSON Logs from FastAPI to Grafana Loki via Grafana Alloy

Metrics tell you *which* endpoint failed; only logs tell you *why*. This note condenses a working lab (`grafana-observability-labs/labs/05-structured-logs-loki-alloy`) that wires **FastAPI → shared volume → Grafana Alloy → Grafana Loki → Grafana** with one rule above all: **index only low-cardinality labels, keep everything else in the JSON body and filter it with `| json`**.

## The architecture in one line

Loki does **not** index full text (unlike Elasticsearch): it indexes small **stream labels** (`service`, `env`, `level`) and stores compressed JSON chunks. Every unique label combination is a separate stream — which is why label choice is the whole game.

![Diagram 1 — howto-structured-json-logs-loki-alloy](howto-structured-json-logs-loki-alloy-excalidraw-1.svg)

## Step 1 — Emit compact single-line JSON from the app

```python
class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
            "level": record.levelname,
            "service": SERVICE_NAME,
            "env": APP_ENV,
            "message": record.getMessage(),
        }
        for key in ("route", "status", "latency_ms", "request_id", "user_id", "error_code"):
            value = getattr(record, key, None)
            if value is not None:
                payload[key] = value
        return json.dumps(payload, separators=(",", ":"))
```

Key details: `separators=(",", ":")` strips whitespace (compact on disk/network); structured context (`route`, `latency_ms`, `error_code`) is attached per-record so you never need brittle regex stages later. **Never pretty-print** (`indent=2`) — a multi-line log event splits into multiple lines and breaks `| json` parsing.

## Step 2 — Alloy pipeline (`config.alloy`)

```alloy
local.file_match "orders_logs" {
  path_targets = [{"__path__" = "/var/log/orders-api/*.log"}]
  sync_period  = "5s"
}

loki.source.file "orders_api" {
  targets    = local.file_match.orders_logs.targets
  forward_to = [loki.process.parse_json.receiver]
}

loki.process "parse_json" {
  stage.json {
    expressions = { level = "level", service = "service", env = "env" }
  }
  stage.labels {
    values = { level = "", service = "", env = "" }
  }
  forward_to = [loki.write.local_loki.receiver]
}
```

`stage.json` extracts fields, `stage.labels` promotes **only** `level`, `service`, `env` to index labels; `loki.write` pushes to `http://loki:3100/loki/api/v1/push`.

## Step 3 — Loki retention

In `loki-config.yml`, Loki v3 runs the `tsdb` schema (`v13`) with `compactor.retention_enabled: true` and a `168h` retention period. **Gotcha:** setting `retention_period` without `retention_enabled: true` silently keeps chunks forever.

## Step 4 — Run the lab

```bash
git clone https://github.com/prashantsingh12/grafana-observability-labs.git
cd grafana-observability-labs/labs/05-structured-logs-loki-alloy
docker compose up --build
# second terminal:
python traffic.py
```

Alloy component graph: `http://localhost:12345`. Grafana dashboard: `http://localhost:3000` → Dashboards → *Observability Labs* → *Lab 05*. Teardown with `docker compose down -v`.

## The label decision table (the core lesson)

| JSON field | Where it belongs | Why |
| --- | --- | --- |
| `service`, `env`, `level` | **Stream label** | Bounded value sets → fast stream lookup |
| `route`, `status`, `error_code` | JSON body, filter with `\| json` | Semi-bounded; body filtering is cheap enough |
| `request_id`, `user_id` | JSON body | Unbounded IDs explode into thousands of streams and spike memory |
| `latency_ms` | JSON body | Numeric timing for LogQL metrics |

This matches the official Loki docs: never label pod names, instance/request/trace IDs, IPs, or status codes. Query high-cardinality values from the content:

```logql
{service="orders-api", env="prod"} | json | user_id="usr_1012"
```

## Alloy vs Promtail

Promtail only collects logs; **Grafana Alloy** unifies logs, Prometheus metrics, and OpenTelemetry traces in one collector — it is the forward-looking choice for new deployments.

## Production checklist

- Redact PII **inside Alloy** before logs leave the host.
- Pin dashboard/tenant UIDs in Git (`uid: loki`, `"uid": "loki-structured-logs-lab05"`); move Loki storage from local disk to S3/GCS.
- Disable `GF_AUTH_ANONYMOUS_ENABLED=true` and set container CPU/memory limits.

## References

- [Structured JSON Logs in Grafana Loki with Grafana Alloy (DEV.to, Prashant Singh)](https://dev.to/_prashantsingh/structured-json-logs-in-grafana-loki-with-grafana-alloy-38c5)
- [Lab 05 source — grafana-observability-labs](https://github.com/prashantsingh12/grafana-observability-labs/tree/main/labs/05-structured-logs-loki-alloy)
- [Grafana Loki label best practices (official docs)](https://grafana.com/docs/loki/latest/get-started/labels/)
- [Grafana Loki cardinality guidance (official docs)](https://grafana.com/docs/loki/latest/operations/cardinality/)

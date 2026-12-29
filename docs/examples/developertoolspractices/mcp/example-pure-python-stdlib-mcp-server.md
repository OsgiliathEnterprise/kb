---
title: Minimal pure-Python stdio MCP server with JSON-RPC 2.0
diataxis: Example
domain: developer-tools-practices
topic: mcp
source: DEV.to Tech News
source_url: https://dev.to/gabriel_nio/building-zero-proxy-mcp-servers-in-pure-python-for-aws-finops-cloud-architecture-35ee
date: '2026-12-27'
keywords:
- knowledge-base
- mcp
- developer-tools-practices
- examples
---
# Minimal pure-Python stdio MCP server with JSON-RPC 2.0

This example implements the pattern described in the article without external Python packages: newline-delimited JSON-RPC over standard input/output, one tool, and structured `isError` results. The cost calculation is illustrative and must not be treated as current AWS pricing.

```python
#!/usr/bin/env python3
import json
import sys

TOOLS = [
    {
        "name": "estimate_nat_s3_savings",
        "description": "Estimate monthly savings from replacing NAT Gateway S3 egress with a VPC Gateway Endpoint.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "monthly_s3_gb": {"type": "number", "description": "GB/month sent to S3 through NAT Gateway"},
                "nat_gateways_count": {"type": "integer", "default": 2},
            },
            "required": ["monthly_s3_gb"],
        },
    }
]


def call_tool(name, args):
    if name != "estimate_nat_s3_savings":
        return {"ok": False, "error": f"Unknown tool: {name}"}
    try:
        gb = float(args.get("monthly_s3_gb", -1))
        nats = int(args.get("nat_gateways_count", 2))
    except (TypeError, ValueError):
        return {"ok": False, "error": "monthly_s3_gb must be numeric and nat_gateways_count must be an integer"}
    if gb <= 0 or nats < 1:
        return {"ok": False, "error": "monthly_s3_gb must be > 0 and nat_gateways_count >= 1"}
    monthly = round(gb * 0.045, 2)
    return {
        "ok": True,
        "monthly_savings_usd": monthly,
        "annual_savings_usd": round(monthly * 12, 2),
        "nat_base_hourly_still_billed_usd": round(nats * 32.85, 2),
        "terraform_fix": 'resource "aws_vpc_endpoint" "s3" { vpc_endpoint_type = "Gateway" }',
    }


def handle_rpc(req):
    req_id = req.get("id")
    method = req.get("method", "")
    params = req.get("params") or {}
    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2025-03-26",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "aws-finops-mini-mcp", "version": "1.0.0"},
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        res = call_tool(params.get("name", ""), params.get("arguments") or {})
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "isError": not res.get("ok", False),
                "content": [{"type": "text", "text": json.dumps(res)}],
            },
        }
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": "Unknown method"}}


if __name__ == "__main__":
    for line in sys.stdin:
        if not line.strip():
            continue
        response = handle_rpc(json.loads(line))
        if response is not None:
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()
```

## Test

Save the code as `mcp_finops_server.py`, then send three requests:

```bash
printf '%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}' \
  '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"estimate_nat_s3_savings","arguments":{"monthly_s3_gb":100,"nat_gateways_count":2}}}' \
  | python3 mcp_finops_server.py
```

The example was executed with Python 3.14. The initialize response advertised protocol version `2025-03-26`, `tools/list` returned one tool, and the test call returned `monthly_savings_usd: 4.5` and `annual_savings_usd: 54.0` for 100 GB. Keep diagnostic logging on stderr so stdout remains protocol traffic.

Protocol compatibility: the example advertises `2025-03-26`, while the official MCP documentation now points to the `2026-07-28` documentation set. Treat this file as a minimal legacy-protocol example, not a complete current MCP server.

## Protocol notes

The official MCP introduction describes MCP as a standard for connecting AI applications to data sources, tools, and workflows. In this stdio example, each input line is one JSON-RPC request and each response is one output line; diagnostics must go to stderr so stdout remains protocol traffic. The `notifications/initialized` method intentionally returns no response. The example implements only initialize, tools/list, tools/call, and unknown-method handling; it does not implement the full MCP lifecycle, transport negotiation, or Streamable HTTP. Consult the documentation matching your client before changing `protocolVersion`.

## References

- [Original DEV.to article](https://dev.to/gabriel_nio/building-zero-proxy-mcp-servers-in-pure-python-for-aws-finops-cloud-architecture-35ee)
- [Official MCP introduction](https://modelcontextprotocol.io/docs/2026-07-28/getting-started/intro)
- [Related pure-Python MCP suite repository](https://github.com/gabhack/apify-cloud-mcp-suite)

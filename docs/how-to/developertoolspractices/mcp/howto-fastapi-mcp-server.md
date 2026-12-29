---
title: How to Expose a FastAPI Function as an MCP Tool
diataxis: How-to Guide
domain: developer-tools-practices
topic: mcp
source: HackerNews / FastAPI official documentation
source_url: https://fastapi.tiangolo.com/tutorial/mcp/
date: 2026-12-28
keywords:
- knowledge-base
- mcp
- developer-tools-practices
- how-to
---
# How to Expose a FastAPI Function as an MCP Tool

FastAPI can create a FastMCP server with `app.mcp()`. The same Python function can then serve both an HTTP path operation and an MCP tool.

## 1. Install MCP support

From the project directory, install FastAPI with its MCP extra:

```bash
uv add "fastapi[standard,mcp]"
```

## 2. Create the server and tool

Create `main.py`:

```python
from fastapi import FastAPI

app = FastAPI()
mcp = app.mcp()

stock = {"plumbus": 5, "portal-gun": 2}


@mcp.tool
def get_stock(item: str) -> int:
    """Get the number of units of an item in stock."""
    return stock.get(item, 0)
```

`app.mcp()` registers the server at `/mcp`. FastMCP uses the function docstring and type annotations to describe the tool and its argument to clients.

## 3. Run and call it

```bash
uv run fastapi dev
```

In another terminal, list and call the tool through Streamable HTTP:

```bash
uv run fastmcp list http://127.0.0.1:8000/mcp
uv run fastmcp call http://127.0.0.1:8000/mcp get_stock item=plumbus
```

The call returns `{"result": 5}`. To use a different path, call `app.mcp("/assistant")` and connect to `http://127.0.0.1:8000/assistant`.

## 4. Secure the MCP tools separately

FastAPI dependencies do **not** automatically apply to MCP tools. A dependency protecting `GET /items/{item}/stock` does not protect `get_stock` when invoked through MCP. A `Depends()` parameter can also become a client-supplied FastMCP argument.

Use a FastMCP authentication provider with `app.mcp(auth=...)`. For shared inventory logic, combine FastAPI's `Depends` with FastMCP's `MCPDepends`:

```python
from typing import Annotated
from fastapi import Depends, FastAPI
from fastmcp.dependencies import Depends as MCPDepends

app = FastAPI()
mcp = app.mcp("/assistant")


def get_inventory() -> dict[str, int]:
    return {"plumbus": 5, "portal-gun": 2}


Inventory = Annotated[
    dict[str, int],
    Depends(get_inventory),
    MCPDepends(get_inventory),
]


@mcp.tool
@app.get("/items/{item}/stock")
def get_stock(item: str, stock: Inventory) -> int:
    """Get the number of units of an item in stock."""
    return stock[item]
```

The HTTP path operation uses `Depends(get_inventory)`; the MCP tool uses `MCPDepends(get_inventory)`. Only `item` is supplied by the caller in either case. If the dependency has sub-dependencies, both FastAPI and FastMCP must be able to resolve them. See `fastapi-mcp-auth.excalidraw` for the two authentication boundaries.

By default, anyone who can reach the MCP server can call its tools. FastMCP authentication applies to HTTP-based transports; STDIO inherits the security of the local execution environment. If a gateway enforces authentication, also prevent direct access to the MCP server.

## Deployment

When deploying on a public domain, set `FASTAPI_PUBLIC_URL` to the application's public URL, for example `https://api.example.com`, so FastMCP accepts requests for that host. FastAPI Cloud sets this variable automatically.

## References

- [FastAPI: MCP — Model Context Protocol](https://fastapi.tiangolo.com/tutorial/mcp/)
- [FastMCP: Server authentication](https://gofastmcp.com/docs/servers/auth/authentication)
- [FastMCP: Dependency injection](https://gofastmcp.com/docs/servers/dependency-injection)
- [FastAPI: Deployment](https://fastapi.tiangolo.com/deployment/)

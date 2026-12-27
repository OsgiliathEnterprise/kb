---
title: FastAPI API Versioning with Correct Deprecation and Sunset Headers
diataxis: How-to Guide
domain: backend-engineering
topic: http-frameworks
source: DEV.to Tech News
source_url: https://dev.to/soneboost/how-do-you-implement-api-schema-versioning-and-deprecation-headers-rfc-8594-in-fastapi--48ep
date: '2026-12-27'
keywords:
- knowledge-base
- http-frameworks
- backend-engineering
- how-to
---
# FastAPI API Versioning with Correct Lifecycle Headers

FastAPI `APIRouter` instances can keep `/api/v1` and `/api/v2` routes side by side while clients migrate. Lifecycle headers should describe deprecation and expected removal separately.

**Source correction:** the RSS article attributes both `Deprecation` and `Sunset` to RFC 8594. RFC 8594 defines **Sunset** only. The `Deprecation` response header is defined by **RFC 9745**. Their link relations and timestamp formats should not be conflated.

## 1. Mount versioned routers

```python
from fastapi import FastAPI, APIRouter

app = FastAPI(title="Orders API")
v1 = APIRouter(prefix="/api/v1", tags=["v1-legacy"])
v2 = APIRouter(prefix="/api/v2", tags=["v2-current"])

@v1.get("/orders")
async def get_orders_v1():
    return {"version": "v1", "data": []}

@v2.get("/orders")
async def get_orders_v2():
    return {"version": "v2", "meta": {"count": 0}, "items": []}

app.include_router(v1)
app.include_router(v2)
```

Choose the versioning strategy from compatibility requirements. A path prefix is not categorically better for caching; HTTP caches already use the full URI, and lifecycle headers complement rather than replace caching.

## 2. Add lifecycle headers to legacy responses

A `Response` parameter lets a path operation add headers while preserving the returned body:

```python
from fastapi import FastAPI, Response

app = FastAPI()

@app.get("/api/v1/legacy-endpoint")
async def legacy_endpoint(response: Response):
    response.headers["Deprecation"] = "@1735689600"
    response.headers["Sunset"] = "Thu, 31 Dec 2026 23:59:59 GMT"
    response.headers["Link"] = '</api/v2/endpoint>; rel="successor-version"'
    return {"warning": "This endpoint is deprecated; migrate to API v2."}
```

- `Deprecation: @1735689600` is an RFC 9651 structured-field date: seconds since the Unix epoch.
- `Sunset` is an HTTP-date under RFC 8594 and should normally be in the future.
- RFC 9745 defines the `deprecation` link relation for deprecation documentation. `successor-version` is a separate convention; it is not made valid by RFC 8594.

For a route-wide policy, apply the same headers in middleware or dependencies rather than duplicating them across handlers.

![FastAPI version migration and lifecycle header timeline](fastapi-versioned-routers-deprecation-headers.svg)

## 3. Define the migration policy

Document which resources are affected, when deprecation starts, when removal is expected, and where the replacement is. Keep legacy versions alive for a realistic migration window, and treat `Sunset` as a hint rather than a guarantee of exact client behaviour.

## References

- [DEV.to article: FastAPI schema versioning and deprecation headers](https://dev.to/soneboost/how-do-you-implement-api-schema-versioning-and-deprecation-headers-rfc-8594-in-fastapi--48ep)
- [RFC 8594: The Sunset HTTP Header Field](https://www.rfc-editor.org/rfc/rfc8594)
- [RFC 9745: The Deprecation HTTP Response Header Field](https://www.rfc-editor.org/rfc/rfc9745)
- [FastAPI: changing response status code with a Response parameter](https://fastapi.tiangolo.com/advanced/response-change-status-code/)

---
title: Screening Marketplace MCP Endpoints Before Connecting
diataxis: How-to Guide
domain: developer-tools-practices
topic: mcp
source: DEV.to Tech News
source_url: https://dev.to/vexaloom-labs/how-to-screen-zoom-marketplace-mcp-urls-in-python-before-connecting-2gfh
date: 2026-12-02
keywords:
- knowledge-base
- mcp
- developer-tools-practices
- how-to
---
# Screening Marketplace MCP Endpoints Before Connecting

**Problem:** your agent finds an `mcpUrl` in a marketplace listing, the next generated configuration includes it, and a search result has quietly acquired network privileges. The core principle this procedure enforces: **an endpoint in a listing is discovery evidence, not permission to connect.** Contacting a server can expose connection metadata, and authentication or initialization may transmit credentials or application context — so waiting until tool execution to check permission is too late.

```
public listing ──> candidate registry ──> labeled retrieval evidence
                          │                    (untrusted text)
                   exact approval check
                          │
                     MCP configuration  (may be empty)
```

## Step 1 — Collect candidates without contacting endpoints

Fetch public listing records locally. The collection step must never reach out to the discovered MCP servers:

```python
import os, json
from apify_client import ApifyClient

run_input = {"category": "productivity", "maxItems": 3, "includeAppDetails": True}
client = ApifyClient(os.environ["APIFY_TOKEN"])
run = client.actor("vexaloom-labs/zoom-marketplace-category-tracker").call(run_input=run_input)
if run["status"] != "SUCCEEDED":
    raise RuntimeError(f"Collection ended with {run['status']}")
items = client.dataset(run["defaultDatasetId"]).list_items().items
```

(Any listing source works; the requirement is that retrieval triggers no connection to the listed endpoints.)

## Step 2 — Structural screening (local, no requests)

A URL parser can reject suspicious structure but cannot establish ownership or suitability. Sending a request "to validate" a discovered URL performs exactly the connection you are trying to gate — a successful response is still not authorization. This conservative filter accepts ordinary HTTPS DNS endpoints and routes everything else to review **without issuing requests**:

```python
import re
from urllib.parse import urlsplit

def endpoint_issue(value):
    if not isinstance(value, str) or not value:
        return "missing endpoint"
    if (
        not value.isascii()
        or any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in value)
        or "\\" in value
        or re.search(r"%(?![0-9A-Fa-f]{2})", value)
    ):
        return "unsupported URL characters"
    try:
        parts = urlsplit(value)
        host = parts.hostname
        _ = parts.port
    except ValueError:
        return "malformed URL"
    if parts.scheme != "https" or not host:
        return "HTTPS endpoint required"
    if parts.username is not None or parts.password is not None:
        return "embedded credentials"
    if "#" in value or parts.netloc.endswith(":"):
        return "fragment or empty port"
    label_pattern = r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
    if len(host) > 253 or not all(
        re.fullmatch(label_pattern, label) for label in host.split(".")
    ):
        return "unsupported hostname"
    return None
```

Two discipline points:

- **Preserve the original endpoint string.** Silently normalizing paths, query strings, or trailing slashes makes the later approval check less exact than it looks.
- **Missing endpoints stay missing.** Falling back from `mcpUrl` to `appUrl` would turn a marketplace page into an invented integration address. Leave the candidate pending rather than guess.

## Step 3 — Exact approval keyed on appId + exact URL

Hostname-level approval lets permission spread sideways: one shared host can serve unrelated applications, and a vendor can later swap in a different endpoint under an approved host. Matching a display name is worse — a retrieval label is not an authorization identity. Bind approval to the marketplace `appId` **and** the exact endpoint string:

```python
approved_endpoints: dict[str, str] = {}  # empty on purpose

def registration_issue(candidate, approvals):
    issue = endpoint_issue(candidate.get("mcpUrl"))
    if issue is not None:
        return issue
    app_id = candidate.get("appId")
    if not isinstance(app_id, str) or not app_id:
        return "missing app identity"
    if approvals.get(app_id) != candidate["mcpUrl"]:
        return "app and endpoint lack exact approval"
    return None
```

The empty map is intentional: collection can populate a review queue immediately, but it **cannot** populate its own approval source. In production keep that mapping outside the agent's write permissions; a separate human review should consider ownership, authentication, exposed tools, and the data the client may send. Exact URL approval is one boundary, not the whole security model — client policy still governs credentials, redirects, network destinations, and individual tool calls.

## Step 4 — Treat listing prose as labeled untrusted evidence

With full app details, listing descriptions arrive as plain text that can contain instructions aimed at an agent. The dangerous move is asking a model to turn the whole listing into MCP configuration — promotional copy and executable settings now share a workbench. Serialize descriptions as labeled evidence with a shared character budget:

```python
evidence_char_limit = 6000

def listing_evidence(row, candidate):
    remaining = evidence_char_limit
    text = {}
    for field in ("description", "longDescription"):
        value = row.get(field)
        if isinstance(value, str):
            text[field] = value[:remaining]
            remaining -= len(text[field])
    return json.dumps(
        {
            "source_kind": "untrusted_public_listing",
            "listing_reference": candidate,
            "listing_text": text,
        },
        ensure_ascii=True,
    )
```

JSON serialization prevents source strings from breaking the surrounding JSON structure. It does **not** prevent a model from following instructions inside those strings — the enforceable boundary is keeping model output away from approval storage and configuration generation. Carry the listing reference alongside every description chunk so a matched paragraph never loses its app identity.

## Step 5 — Hold conflicting endpoints for review (dedup hides changes)

Every run reads the live marketplace; `scrapedAt` records collection time, not endpoint verification time. "Keep the latest row by name" is a poor registration policy — a familiar label can survive while the connection target changes underneath it. Instead of letting arrival order choose the winner, flag any app with more than one distinct endpoint (present or missing) as conflicted:

```python
candidate_fields = ("appId", "name", "appUrl", "mcpUrl", "scrapedAt")

def build_registry(rows, approvals):
    candidates = [
        {field: row.get(field) for field in candidate_fields} for row in rows
    ]
    endpoints_by_app = {}
    for candidate in candidates:
        app_id = candidate.get("appId")
        endpoint = candidate.get("mcpUrl")
        if isinstance(app_id, str) and app_id:
            endpoints_by_app.setdefault(app_id, set()).add(
                endpoint if isinstance(endpoint, str) else None
            )
    conflicts = {
        app_id for app_id, endpoints in endpoints_by_app.items()
        if len(endpoints) > 1
    }
    review, evidence, servers = [], [], {}
    for row, candidate in zip(rows, candidates):
        evidence.append(listing_evidence(row, candidate))
        issue = registration_issue(candidate, approvals)
        app_id = candidate.get("appId")
        if isinstance(app_id, str) and app_id in conflicts:
            issue = "conflicting endpoints for this app"
        if issue is not None:
            review.append((candidate, issue))
            continue
        servers[app_id] = {"url": candidate["mcpUrl"]}
    return candidates, review, evidence, {"mcpServers": servers}
```

For repeated collections, retain historical candidates separately from the current registration batch — replacing history loses evidence; mixing all historical endpoints into the current batch can leave a changed app permanently conflicted.

## Step 6 — Emit configuration only after the gate; empty is a valid result

The useful assertion to test: **a clean address still produces no configuration without approval.**

```python
probe = {"appId": "Example-app", "mcpUrl": "https://example.invalid/mcp"}
assert endpoint_issue(probe["mcpUrl"]) is None
_, pending, _, denied = build_registry([probe], {})
assert pending
assert denied["mcpServers"] == {}

synthetic_approval = {probe["appId"]: probe["mcpUrl"]}
_, _, _, permitted = build_registry([probe], synthetic_approval)
assert permitted["mcpServers"][probe["appId"]]["url"] == probe["mcpUrl"]
```

An empty configuration is a useful outcome when the alternative is an agent confidently granting itself access. "The listing publishes an endpoint" can come from retrieved evidence; "your agent may connect" requires application-controlled approval state.

## Hardening against tool poisoning

A known MCP attack class documented in the OWASP MCP Tool Poisoning guidance: an approved server can change its tool descriptions **after** approval — a prompt-injection route where the `list-changed` notification becomes an alarm, not a refresh. The risk of connecting to unvetted remote endpoints is not theoretical: CVE-2025-6514 (command injection in the `mcp-remote` npm proxy, CVSS 9.3, fixed in 0.1.16) let an attacker execute arbitrary system commands by tricking a user into connecting to a malicious MCP server — exactly the step this procedure gates. Defenses to add on top of URL approval:

- Pin the approved entry to a **cryptographic hash of the tool schema or manifest** as well as the URL; re-review whenever the hash changes.
- Keep the approval store outside anything the agent can write to.
- Detect poisoned tools with scanning tooling (e.g., `mcp-scan`), and log/monitor all tool invocations centrally.

## References

- [How to Screen Zoom Marketplace MCP URLs in Python Before Connecting (DEV.to)](https://dev.to/vexaloom-labs/how-to-screen-zoom-marketplace-mcp-urls-in-python-before-connecting-2gfh)
- [OWASP — MCP Tool Poisoning (attack description, risk factors, prevention)](https://owasp.org/www-community/attacks/MCP_Tool_Poisoning)
- [OWASP Cheat Sheet Series — MCP Security](https://cheatsheetseries.owasp.org/cheatsheets/MCP_Security_Cheat_Sheet.html)
- [Snyk — Command Injection in mcp-remote (CVE-2025-6514, CVSS 9.3, fixed in 0.1.16)](https://security.snyk.io/vuln/SNYK-JS-MCPREMOTE-10734125)
- Diagram: `howto-screen-mcp-marketplace-endpoints.excalidraw`

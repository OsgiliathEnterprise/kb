---
title: 'MCPKit Studio: OpenAPI Agent-Readiness and Generated Tool Contracts'
diataxis: Example
domain: developer-tools-practices
topic: mcp
source: DEV.to Tech News
source_url: https://dev.to/ellootools/from-openapi-to-mcp-in-one-click-scoring-your-apis-agent-readiness-and-generating-the-server-31fb
date: 2026-12-22
keywords:
- knowledge-base
- mcp
- developer-tools-practices
- examples
---
# MCPKit Studio: OpenAPI Agent-Readiness and Generated Tool Contracts

This example demonstrates the static checks and generated tool contract described by MCPKit Studio. The article's **42/100 to 96/100** result is the author's tool demonstration, not an independent benchmark or a security certification.

## 1. The 100-point rubric

| Block | Points | Concrete checks |
|---|---:|---|
| Tool clarity | 25 | `operationId`, summary, description, and a “when to use” cue |
| Input schema quality | 25 | Typed and described parameters, bounded parameter count, path parameters, body fields, examples, and enums |
| Safety and human approval | 20 | Human-approval and destructive-operation markers, plus a documented rate limit |
| Auth, errors, and limits | 15 | Success/error schemas, 4xx and 429 responses, and `securitySchemes` |
| Agent distribution kit | 15 | Generated MCP configuration, tool manifest, server scaffolds, and agent documentation |

The sample's high-severity findings include a missing `operationId`, an unflagged destructive `DELETE`, an undocumented write operation, a missing response schema, and missing `securitySchemes`.

For the sample, the before/after block scores are clarity **7.5→25/25**, schema **15.2→20.7/25**, safety **13.1→20/20**, contract **6.2→15/15**, and distribution kit **0→15/15**, totaling **42→96**.

The article's detailed rubric includes summaries of at most 80 characters, descriptions of at least 40 characters, and a budget of six parameters per tool. Its sample produces 36 findings. Auto-Generate leaves the eight-parameter endpoint and parameters without real examples or enums unresolved, which is why the result is 96/100 rather than 100/100 with five residual findings.

## 2. What generation changes

The article says Auto-Generate derives missing operation IDs and descriptions, documents parameters, adds approval markers to write routes, adds 400 and 429 responses with a shared error schema, and adds the selected authentication scheme. It also generates a nine-file Agent Pack containing MCP client configuration, a tool manifest, TypeScript and Python server scaffolds, `llms.txt`, agent instructions, and a CLI wrapper.

A concrete generated CLI invocation shown by the article is:

```bash
node mcpkit-cli.mjs listInvoices limit=5
```

The browser tool is an offline single HTML file. Its optional AI-assisted description improvement sends requests only to the selected provider and keeps the API key in `localStorage`; review that path before entering credentials, and do not confuse it with the rule-based offline scorer.

## 3. Normalized tool-manifest example

The following valid JSON reproduces the article's `deleteInvoice` manifest example, preserving its annotation values:

```json
{
  "name": "deleteInvoice",
  "description": "Delete an invoice after human approval.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "invoiceId": {
        "type": "string",
        "description": "The unique invoice identifier."
      }
    },
    "required": ["invoiceId"]
  },
  "annotations": {
    "readOnlyHint": false,
    "destructiveHint": true,
    "idempotentHint": true,
    "openWorldHint": true
  },
  "humanApprovalRequired": true
}
```

**Compatibility caveat:** `humanApprovalRequired` is a MCPKit-specific field in this example, not a standard MCP Tool field in the 2026-07-28 specification. Likewise, the article's `x-mcp-human-approval` and `x-mcp-destructive` OpenAPI extensions only help if the generator and runtime implement them. Do not assume that a client enforces approval merely because the manifest contains the field.

The MCP specification instead requires servers to validate inputs, implement access controls, rate-limit invocations, and sanitize outputs. Clients should confirm sensitive operations, show the inputs, validate results, use timeouts, and log tool usage. Tool annotations are untrusted unless they come from a trusted server. The current specification also defines an `input_required` tool result with elicitation for requesting additional input; an application can use that mechanism when a standard interactive flow is appropriate.

## 4. Review generated artifacts before production

1. Diff every generated tool name, description, schema, and annotation against the OpenAPI operation.
2. Enforce approval and destructive-operation policy in the MCP server or API authorization layer, not only in prose or a custom manifest field.
3. Test denied calls, malformed inputs, rate limits, retries, and duplicate writes.
4. Review the generated TypeScript or Python scaffold for credential handling and error behavior.
5. Treat the rubric score as a static lint result; use scripted agent tasks to test actual tool selection and failure recovery.

![OpenAPI to MCP tool generation and approval boundary](mcpkit-openapi-agent-readiness.svg)

## References

- [DEV.to: From OpenAPI to MCP in one click — original RSS article](https://dev.to/ellootools/from-openapi-to-mcp-in-one-click-scoring-your-apis-agent-readiness-and-generating-the-server-31fb)
- [MCPKit Studio](https://ellootools.com/mcpkit/)
- [Model Context Protocol 2026-07-28: Tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)
- [Model Context Protocol 2025-06-18: Tools](https://modelcontextprotocol.io/specification/2025-06-18/server/tools)

## Related

- [[howto-map-http-api-parameters-to-mcp-tool-schemas]] — mapping HTTP parameters into MCP input schemas
- [[explanation-tool-descriptions-are-the-contract]] — treating MCP descriptions as a load-bearing interface

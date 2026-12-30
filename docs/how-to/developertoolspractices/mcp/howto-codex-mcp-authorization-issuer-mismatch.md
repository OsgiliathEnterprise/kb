---
title: Fix Codex MCP Authorization Server Issuer Mismatch
diataxis: How-to Guide
domain: developer-tools-practices
topic: mcp
source: DEV.to Tech News
source_url: https://dev.to/grokster558/codex-authorization-server-issuer-mismatch-on-an-mcp-server-and-the-fix-2b4p
date: '2026-12-29'
keywords:
- knowledge-base
- mcp
- developer-tools-practices
- how-to
---
# Fix Codex MCP Authorization Server Issuer Mismatch

`Authorization server issuer mismatch` can be a Codex client bug or a server metadata error. Update Codex first, then compare the two metadata documents instead of changing the OAuth issuer blindly.

## 1. Update and retry

```bash
npm install -g @openai/codex@latest
codex mcp login NAME
```

The article reports that Codex 0.180.0 stopped using the MCP server URL itself as the expected sign-in address. If upgrading does not fix the error, inspect the server metadata.

## 2. Compare the metadata

The protected-resource document advertises the sign-in service in `authorization_servers`. RFC 8414 section 3.3 compares the authorization server's `issuer` with the identifier used to construct its well-known metadata URL. The protected-resource `authorization_servers` link is a separate discovery rule from MCP/RFC 9728; do not cite RFC 8414 alone for that link. Operationally, the selected server's `issuer` and metadata URL must identify the same service, and `authorization_servers` must point to that service.

For a sign-in service at `https://api.example.com/api/auth`, the protected-resource document should contain:

```json
{
  "resource": "https://api.example.com/mcp",
  "authorization_servers": ["https://api.example.com/api/auth"]
}
```

The authorization-server document should declare:

```json
{
  "issuer": "https://api.example.com/api/auth",
  "authorization_endpoint": "https://api.example.com/api/auth/oauth2/authorize"
}
```

Serve that document at the path implied by its issuer:

```text
https://api.example.com/.well-known/oauth-authorization-server/api/auth
```

Keep the old well-known route as well if existing clients still use it. Do not shorten `issuer` to the host merely to make the error disappear: token validators may compare that value too.

## 3. Verify both documents

```bash
curl -s https://api.example.com/.well-known/oauth-protected-resource/mcp \
  | jq -r '.authorization_servers[0]'

curl -s https://api.example.com/.well-known/oauth-authorization-server/api/auth \
  | jq -r '.issuer'
```

For this single-server example, the two printed values must be identical. With multiple authorization servers, compare each selected entry with its own metadata issuer rather than requiring all entries to be equal. Test the complete sign-in flow with Codex and with any other client that must remain supported.

## Better Auth and non-OAuth cases

With Better Auth, prefer the MCP plugin's metadata handler over a hand-written `authorization_servers: [process.env.APP_URL]`, which often omits `/api/auth`. If a custom route is needed, the article shows `oauthProviderAuthServerMetadata(auth)` as the Next.js route handler. For a route outside `/api/auth/*`, Better Auth documents that a separate well-known route is required; keep that route aligned with the issuer.

If the server uses a static bearer token rather than OAuth, configure it through an environment variable instead:

```bash
codex mcp add NAME --url https://mcp.example.com/mcp \
  --bearer-token-env-var EXAMPLE_TOKEN
```

The article's issuer tests are limited to its own test server and Better Auth; Microsoft Entra and other providers need separate validation.

## Metadata compatibility checks (verified 2026-12-29)

- RFC 9728 defines `authorization_servers` as OAuth authorization-server issuer identifiers, not arbitrary MCP endpoint URLs. Compare each selected issuer with the RFC 8414 metadata rather than treating the two discovery documents as interchangeable.
- In the author's Codex 0.180.0 tests, a trailing slash after a path (`/api/auth/`) still caused refusal, while a host-only trailing slash was ignored. Preserve the exact issuer text and test each client instead of normalizing identifiers blindly.

## References

- [DEV.to article: Codex issuer mismatch and fix](https://dev.to/grokster558/codex-authorization-server-issuer-mismatch-on-an-mcp-server-and-the-fix-2b4p)
- [RFC 8414, section 3.3: authorization server metadata](https://www.rfc-editor.org/rfc/rfc8414#section-3.3)
- [Better Auth OAuth provider documentation](https://better-auth.com/docs/plugins/oauth-provider)
- [RFC 9728: protected resource metadata](https://www.rfc-editor.org/rfc/rfc9728)
- [MCP authorization specification](https://modelcontextprotocol.io/specification/2025-06-18/basic/authorization)

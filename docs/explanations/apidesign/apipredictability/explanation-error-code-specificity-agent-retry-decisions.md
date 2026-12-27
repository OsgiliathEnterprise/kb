---
title: Why Error-Code Specificity Decides Whether an API Client (or Agent) Can Retry
  Safely
diataxis: Explanation
domain: api-design
topic: api-predictability
source: DEV.to Tech News
source_url: https://dev.to/aws-builders/opensandbox-told-me-my-request-body-was-invalid-i-hadnt-sent-one-2o03
date: 2026-12-17
keywords:
- knowledge-base
- api-predictability
- api-design
- explanations
---
# Why Error-Code Specificity Decides Whether an API Client (or Agent) Can Retry Safely

An API response carries two channels of meaning: a **human-readable message** and a **machine-readable code**. When the code is wrong, humans still cope — but clients and AI agents that branch on the code make destructive decisions. A real case from OpenSandbox illustrates the failure mode and the fix precisely.

## The bug: a correct message, a misleading code

`GET /command/status/does-not-exist` against OpenSandbox returned HTTP 404 with:

```json
{
  "code": "INVALID_REQUEST_BODY",
  "message": "command not found: does-not-exist"
}
```

The message is right; the code is nonsense — the client never sent a body. A human reading the message checks the command ID. A client branching on `code` is told to "fix a body you never sent" and has no reliable signal that this is a *not-found* condition.

## Why this matters more for agents

Consider an MCP tool that starts a command in a sandbox and returns an ID; a second tool later polls `GET /command/status/<id>`. If the lookup fails, **should the agent re-run the command?** The row the command writes might already exist — all we know is the runtime does not recognize the ID. Re-running could duplicate the row. To decide safely, the agent needs to *recognize the failure class* — and it must not depend on the exact wording of an English message. Error codes are the machine interface for that decision.

## The fix (OpenSandbox PR #3533)

Follow the existing convention (specific codes already existed for missing sessions/contexts) and add `COMMAND_NOT_FOUND`, mapped from the runtime's `ErrCommandNotFound` in **both** handlers that can encounter the same missing ID (status and logs):

| Request | HTTP status | Code after the change |
|---|---|---|
| Status for an unknown ID | 404 | `COMMAND_NOT_FOUND` |
| Logs for an unknown ID | 404 | `COMMAND_NOT_FOUND` |
| Logs with an invalid cursor | 400 | `INVALID_REQUEST_BODY` |

Two design details worth copying:

1. **Consistency across handlers.** The same logical condition (unknown command ID) must produce the same code on every route — clients branch on code, not route.
2. **Do not over-apply the new code.** The logs handler can *also* reject a request for an invalid cursor; blindly replacing every error in that handler with `COMMAND_NOT_FOUND` would have introduced a new misleading response. The 400/`INVALID_REQUEST_BODY` row was deliberately preserved.
3. **Check the blast radius before changing codes.** The author verified the OpenAPI spec (404 already documented, error `code` typed as a free string) and grepped the SDKs/CLI for dependencies on the old value — so the fix fit entirely in the server, no coordinated client release.

## The test that actually catches the bug

The regression test is a lesson in assertion strength — the first two assertions would have passed against the *buggy* implementation:

```go
require.Equal(t, http.StatusNotFound, w.Code)          // old response also 404
var resp model.ErrorResponse
require.NoError(t, json.Unmarshal(w.Body.Bytes(), &resp)) // old body was valid JSON
require.Equal(t, model.ErrorCodeCommandNotFound, resp.Code) // ONLY this line fails on the old code
```

An error-contract test that checks only status + "is it JSON" cannot catch a wrong error code. The semantic assertion on the code field is the minimum bar.

## Design rules to take away

- Every distinct failure class deserves its own stable code; messages are for humans, codes are for branching.
- Same condition → same code across all endpoints that can surface it.
- Preserve genuinely different conditions (400 cursor vs 404 not-found) when refactoring codes.
- Test the *code value*, not just the status — otherwise the bug survives the test suite.
- When the consumer is an agent deciding whether to retry, ambiguity defaults to a dangerous action (duplicate side effects); specificity lets the tool fail closed and check state before retrying.

## Consistent error envelope (RSS 2026-12-27)

A second article proposes one nested envelope for every endpoint:

```json
{
  "error": {
    "code": "user_not_found",
    "message": "No user with that id.",
    "requestId": "req_123"
  }
}
```

The three fields serve different consumers: `code` is the stable machine branch point, `message` is safe human guidance, and `requestId` connects a client report to server logs. Apply the same envelope to validation errors, including the failing field and reason; avoid account-existence disclosure on authentication failures; return generic public details for unexpected failures while retaining diagnostics in logs; and keep HTTP status semantics intact.

This complements the flat `code` convention above. Choose one canonical envelope and map it consistently across handlers rather than allowing flat and nested variants to accumulate. Contract tests should assert the semantic code and request correlation fields, not merely JSON validity or HTTP status.

## References

- [OpenSandbox told me my request body was invalid. I hadn't sent one. (DEV.to)](https://dev.to/aws-builders/opensandbox-told-me-my-request-body-was-invalid-i-hadnt-sent-one-2o03)
- [DEV.to: your API needs a boring error shape](https://dev.to/psrockstar098/your-api-needs-a-boring-error-shape-2760)
- [OpenSandbox PR #3533 (GitHub)](https://github.com/opensandbox-group/OpenSandbox/pull/3533)

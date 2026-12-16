---
title: 'WebMCP in Practice: Building an In-Browser Agent Harness on Your Existing
  UI'
diataxis: Tutorial
domain: AI-LLM
topic: GenAI-App-Frameworks
source: DZone AI/ML
source_url: https://dzone.com/articles/webmcp-ai-agents
date: 2026-12-16
keywords:
- knowledge-base
- GenAI-App-Frameworks
- AI-LLM
- tutorials
---
# WebMCP in Practice: Building an In-Browser Agent Harness on Your Existing UI

**WebMCP** is an emerging browser API (W3C Web Machine Learning Community Group draft) that lets a web page expose its own UI actions as structured **tools** to AI agents, via `document.modelContext`. Instead of building a second, backend-only capability layer for agentic features, the agent drives the *existing* UI path — and the user watches their familiar app do the work.

This note walks through the hands-on tutorial from DZone (an HR time-off planner demo) and enriches it with the current spec/implementation status.

## Two ways to build an agentic experience

[tutorial-webmcp-in-browser-harness-architecture.excalidraw](tutorial-webmcp-in-browser-harness-architecture.svg) — server-side MCP harness vs. browser-side WebMCP harness.

In the standard architecture, a natural-language ask goes to a **harness you run on your own infrastructure** — RAG layer, memory, tools, MCP servers — which talks to the LLM and returns the answer. The harness, the MCP servers, and the inference bill are all yours.

In the WebMCP architecture, the harness lives **in the user's browser tab**, built from the JavaScript you already have. Four consequences follow:

1. The agentic harness moves out of your backend to the browser — no dedicated agentic infra to spin up.
2. **No new authorization/login flows**: agentic actions run in the real user session, so your server-side authz still governs everything.
3. Agentic actions are **not new capabilities** — they are another means of calling existing UI actions (same Redux dispatches and API calls as the manual form).
4. More freedom over **who pays the inference cost** — the user can bring their own key.

Note the distinction from backend MCP: WebMCP runs entirely client-side in the tab; it is not a server, and uses no HTTP/SSE/stdio transports. The page itself *is* the tool registry. (It also currently supports only Tools — not the Resources or Prompts primitives of backend MCP.)

## Try it: the HR time-off planner demo

Prerequisites: Git, Node.js ≥ 24, pnpm, latest Chrome with the WebMCP flag enabled at `chrome://flags/#enable-webmcp-testing`, and an Anthropic API key.

```bash
git clone https://github.com/anujkumartech/hcm-webmcp
cd hcm-webmcp
pnpm install && pnpm db:reset
pnpm dev   # open http://localhost:5173, demo credentials in apps/api/src/db/seed/seedData.ts
```

Log in, open **My time off**, click the sparkle button to launch the assistant, paste your API key, and try prompts like *"apply leave next Monday"* or *"list my pending vacation requests."*

## The request flow

1. The user asks a natural-language question ("apply sick leave tomorrow").
2. The harness reads the page's tool definitions with `document.modelContext.getTools()` and sends them plus the question to the LLM.
3. The LLM selects the right tool and constructs the payload.
4. The harness runs the tool with `document.modelContext.executeTool()` — the tool updates the UI and calls your existing backend through the same path the UI uses.
5. App state updates visibly; output can be shared back with the LLM for summarization.
6. The LLM produces a summary shown in the chat window.

## Core code

```typescript
// apps/web/src/modules/timeoff/tools/submitTimeOffRequest.ts
export function createSubmitTimeOffRequestTool(dispatch: AppDispatch): ModelContextTool {
  return {
    name: "submit_time_off_request",
    description: "Create a time-off request for the logged-in employee. " +
                 "Fills the New request form on screen and submits it.",
    inputSchema: z.toJSONSchema(CreateRequestBodySchema),
    annotations: { readOnlyHint: false },
    execute: (input) => submitTimeOffRequest(dispatch, input),
  };
}

export async function submitTimeOffRequest(dispatch: AppDispatch, input: unknown) {
  const parsed = CreateRequestBodySchema.safeParse(input);
  if (!parsed.success) return invalidToolInput(parsed.error);
  const fields = toDraftFields(parsed.data);
  dispatch(draftUpdated(fields));
  const result = await dispatch(
    timeoffApi.endpoints.createRequest.initiate(toCreateRequestBody(fields)));
  return result.error
    ? rejected(toApiError(result.error))
    : { outcome: "submitted", request: result.data.request };
}

// registration — AbortController signal scopes the tool's lifetime to the component
export function registerWebMCPTool(tool: ModelContextTool): () => void {
  const controller = new AbortController();
  document.modelContext?.registerTool(tool, { signal: controller.signal });
  return () => controller.abort();
}

// the harness
const tools = await document.modelContext.getTools();
const tool = tools.find((candidate) => candidate.name === name);
const result = await document.modelContext.executeTool(tool, input);
```

Key points:

- `name`/`description`/`inputSchema` are what the LLM sees; `execute` is what the browser runs. Schema-validate the input (`safeParse`) — the payload is LLM-generated and therefore untrusted.
- `execute` reuses the **same Redux action and RTK-Query call** as the manual "New request" form — no parallel backend endpoint, so server-side RBAC applies unchanged.
- `annotations.readOnlyHint: false` marks tools that mutate state — useful for harnesses (and future browsers) that gate or confirm destructive actions.

## Current implementation status (verified Dec 2026)

- **Chrome**: Origin Trial live in Chrome 149; early preview needs Chromium ≥ 146.0.7672.0 plus the `#enable-webmcp-testing` flag.
- **Edge**: Origin Trial live in Edge 150.
- **Polyfill**: the `@w3c/webmcp-polyfill` npm package provides `document.modelContext` where it isn't native (tool registration/testing works; connecting to a browser agent still needs native support).
- **APIs**: imperative (`registerTool`) and **declarative** — annotate `<form>` elements with `toolname`/`tooldescription` to turn them into tools without code.
- **Framework hooks**: React `useWebMCP` from `use-webmcp-tool`, Angular `provideExperimentalWebMcpTools`/`declareExperimentalWebMcpTool` from `@angular/core`, Vue `useWebMCP` from `@vueuse/core` — call registration from the hook, not ad-hoc in components.
- The specification is an **evolving draft**, not standards-track. Expect API churn.

## Security perspective

Exposing UI actions as LLM-callable tools widens the prompt-injection surface: anything the user (or injected page content) can steer the LLM toward can now trigger a state-changing action. Defenses follow from the architecture — server-side validation still sees exactly the same API calls as manual UI use, session auth is unchanged, and schema validation rejects malformed payloads. Prefer read-only tools first, mark mutations with `readOnlyHint: false`, and keep destructive flows behind the same confirmations the human UI already requires.

## References

- [DZone: WebMCP in Practice — Letting AI Agents Drive Your UI](https://dzone.com/articles/webmcp-ai-agents) (original tutorial)
- [Demo repository: anujkumartech/hcm-webmcp](https://github.com/anujkumartech/hcm-webmcp)
- [WebMCP draft specification — W3C Web Machine Learning Community Group](https://webmachinelearning.github.io/webmcp)
- [WebMCP implementation status (browsers/agents)](https://github.com/webmachinelearning/webmcp/blob/main/implementation-status.md)
- [Chrome for Developers: WebMCP overview](https://developer.chrome.com/docs/ai/webmcp) and [Imperative API](https://developer.chrome.com/docs/ai/webmcp/imperative-api)

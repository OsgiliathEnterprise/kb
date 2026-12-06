---
title: How to Run Browser Automation with tinybrowser (CDP + W3C WebDriver in a ~19
  MB Rust Binary)
diataxis: How-to Guide
domain: developer-tools-practices
topic: browser-internals
source: HackerNews
source_url: https://tinybrowser.ericc.ch/
date: 2026-12-05
keywords:
- knowledge-base
- browser-internals
- developer-tools-practices
- how-to
---
# How to Run Browser Automation with tinybrowser (CDP + W3C WebDriver in a ~19 MB Rust Binary)

**tinybrowser** is an experimental headless browser shipped as a single **~19 MB Rust binary**. It speaks **Chrome DevTools Protocol** and **W3C WebDriver** (Classic + BiDi), so Playwright and Selenium should work against it, and it also compiles to **WebAssembly** — the project's own demo runs the whole browser inside a normal web page. As of 2026-12-05 it passes **70.4% of Web Platform Tests subtests (62.5% of files)**; check the live [WPT coverage page](https://tinybrowser.ericc.ch/wpt) before depending on a specific API.

Known limitations (from the project itself): JS runs on **QuickJS-ng with no JIT** (JS-heavy pages are slower than V8), there is no out-of-process iframe isolation yet, OS sandboxing is not battle-tested, and rendering is headless one-shot PNGs only. Treat it as a lightweight automation target, not a full browser replacement.

## Goal

Install tinybrowser, start its daemon, and drive it from Playwright (CDP), Selenium/WebDriver Classic, or the WASM SDK.

## Step 1 — Install the binary

Pick one:

```bash
# macOS / Linux
curl -fsSL https://raw.githubusercontent.com/tinybrowser-dev/tinybrowser/main/install.sh | sh

# Windows (PowerShell)
irm https://raw.githubusercontent.com/tinybrowser-dev/tinybrowser/main/install.ps1 | iex

# npm (no global install needed)
npx tinybrowser --help
# or globally:
npm install -g tinybrowser
```

Ensure the install directory (`~/.local/bin`, `%LOCALAPPDATA%\tinybrowser\bin`, or `$PREFIX/bin` on Termux) is on `PATH`, then verify with `tinybrowser --help`, `tinybrowser daemon --help`, and `tinybrowser daemon start --help`.

## Step 2 — Start the daemon (once per profile)

```bash
tinybrowser daemon start            # or: tinybrowser daemon start --port 4444
```

The command waits until the server is bound and a renderer is verified ready, then prints JSON on stdout:

```json
{"profile":"default","pid":12345,"host":"127.0.0.1","port":41234,"url":"http://127.0.0.1:41234"}
```

Manage it with `tinybrowser daemon status` / `tinybrowser daemon stop`; use `tinybrowser daemon serve` for foreground/supervisor mode. The daemon stays open across tabs and commands and serves **both CDP and W3C WebDriver on the same loopback port**.

## Step 3 — Connect a client

**Playwright over CDP** (use the URL printed by `daemon start`):

```js
import { chromium } from "playwright-core"

const browser = await chromium.connectOverCDP("http://127.0.0.1:41234")
const page = browser.contexts()[0].pages()[0]
await page.goto("https://example.com")
console.log(await page.title())
```

**WebDriver Classic:** `POST http://127.0.0.1:<port>/session` on the same port.

**WebDriver BiDi:** connect to `ws://127.0.0.1:<port>/session`.

## Step 4 (alternative) — Use the WebAssembly build instead of the native binary

```bash
npm install @tinybrowser/wasm     # or: bun add @tinybrowser/wasm
```

`@tinybrowser/wasm` ships as a **WASI Preview 2 component**; you pass the component, the module loader, the WASI shims, and the transport. The Node entry needs **Node 22+** (Bun, browsers, and Workers use their own loaders). Keep `core.wasm` next to its two companion modules — the glue reads all three from one directory.

Node quickstart:

```js
import { createTinyBrowser } from "@tinybrowser/wasm"
import { instantiate } from "@tinybrowser/wasm/instantiate"
import {
  createNodeModuleLoader,
  createNodeTransport,
  createNodeWasi,
} from "@tinybrowser/wasm/node"

const browser = await createTinyBrowser({
  instantiate,
  module: createNodeModuleLoader(import.meta.resolve("@tinybrowser/wasm/core.wasm")),
  wasi: createNodeWasi(),
  transport: createNodeTransport(),
})

const tab = browser.createContext().openTab()
const result = await tab.goto("https://example.com/", { waitUntil: "networkidle" })

console.log(result.ok, result.reason, tab.title())
browser.dispose()
```

### `waitUntil` modes (WASM SDK)

| Mode | Resolves when |
| --- | --- |
| `load` | the document's load event fired |
| `domcontentloaded` | DOMContentLoaded fired |
| `networkidle` | no in-flight fetches for 500 ms |
| `quiet` | no in-flight fetches, and load fired or 350 ms passed since content committed |

`goto`, `mount`, `back`, `forward`, and `reload` default to `load`; `restoreTabState` and `waitForIdle` default to `quiet`.

### Core WASM API surface

| Call | What it does |
| --- | --- |
| `createTinyBrowser({ instantiate, module, transport, wasi })` | Boots one engine (fonts, loadFonts, onWake, onError optional) |
| `browser.createContext({ userAgent, storageState })` | A cookie and storage jar; tabs belong to a context |
| `context.openTab(url?, html?)` | Opens a tab; no args → blank `about:blank`; URL + HTML string mounts a document |
| `tab.goto(url, options)` / `tab.mount(url, html, options)` | Navigate / load an HTML string as the document |
| `tab.back()` / `tab.forward()` / `tab.reload()` | History traversal and refetch; empty history is navigation-failed |
| `tab.waitForIdle({ waitUntil })` | Pumps timers and fetches without a new navigation (defaults to `quiet`) |
| `tab.text()` | The rendered document's text |
| `tab.eval(source)` / `tab.evalBounded(source, timeoutMs)` | Runs JS in the page, returns a string; bounded form has its own wall clock |
| `await tab.render(width, height)` | One-shot RGBA frame `{ width, height, rgba }` — bring your own PNG encoder |
| `context.exportStorageState()` / `importStorageState(state)` | Playwright-shaped cookies, origins, optional IndexedDB |
| `tab.exportTabState()` / `restoreTabState(state)` | URL, history, sessionStorage; restore reloads the saved entry |
| `browser.dispose()` | Closes contexts, tabs, and the engine |

## Step 5 — Verify what works for your target pages

Because WPT coverage is partial (70.4% of subtests), run your actual flows against it before wiring it into CI, and check failing tests on the [live WPT page](https://tinybrowser.ericc.ch/wpt) or `latest.json` in the [tinybrowser-wpt-results repo](https://github.com/tinybrowser-dev/tinybrowser-wpt-results).

## Troubleshooting

- **`navigation failed`** is reported for bad certs and dead domains — read the reason string rather than assuming a network outage.
- **JS-heavy pages are slow:** expected — QuickJS-ng has no JIT; budget accordingly or fall back to a V8-based engine for those flows.
- **Sandboxing/isolation gaps:** no out-of-process iframe isolation yet and OS sandboxing is untested; do not expose the daemon beyond loopback.
- **Docs drift:** treat the source as ground truth — `tinybrowser --help` for flags/paths, `crates/wasm/wit/browser.wit` for the WIT interface, `packages/wasm/README.md` for loaders and storage-state schemas (all in the [repo](https://github.com/tinybrowser-dev/tinybrowser)).

## Key takeaways

- One ~19 MB Rust binary gives you CDP + WebDriver Classic + BiDi on a single loopback port — enough for Playwright/Selenium-style automation without a Chromium install.
- The daemon is per-profile and long-lived; it prints its endpoint as JSON, which makes scripting trivial.
- The WASM build (WASI Preview 2 component) lets the same browser run in Node 22+, Bun, browsers, or Workers — useful when you cannot ship a native binary.
- It is explicitly experimental: partial WPT coverage, no JIT JS, one-shot PNG rendering, untested sandboxing. Verify per-API before production use.

## Related notes

- [Cardmark: a 39-line WebAssembly phone benchmark](../../../examples/developertoolspractices/browserinternals/example-cardmark-39-line-wasm-phone-benchmark.md)
- [Wax: a user-friendly WebAssembly syntax (tutorial)](../../../tutorials/programming/webassembly/tutorial-wax-user-friendly-webassembly-syntax.md)

## References

- [tinybrowser project site (source article, install + docs)](https://tinybrowser.ericc.ch/)
- [tinybrowser GitHub repository](https://github.com/tinybrowser-dev/tinybrowser)
- [Live Web Platform Tests coverage](https://tinybrowser.ericc.ch/wpt)
- [@tinybrowser/wasm package README](https://github.com/tinybrowser-dev/tinybrowser/blob/main/packages/wasm/README.md)

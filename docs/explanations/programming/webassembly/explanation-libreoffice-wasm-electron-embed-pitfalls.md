---
title: 'Embedding LibreOffice WASM in Electron: Eight Production Pitfalls, with Measurements'
diataxis: Explanation
domain: programming
topic: webassembly
source: DEV.to Tech News
source_url: https://dev.to/zeweihan/running-libreoffice-wasm-inside-electron-and-turning-llm-edits-into-character-level-word-tracked-1bc5
date: 2026-12-05
keywords:
- knowledge-base
- webassembly
- programming
- explanations
---
# Embedding LibreOffice WASM in Electron: Eight Production Pitfalls, with Measurements

AI WorkDeck's field report on building a `.docx` IDE: **LibreOffice 24.2.8 compiled to WebAssembly** (Allotropia / `zetaoffice` build) embedded in an Electron workbench, topped with a character-level redline engine and a local MCP server. The motivation is concrete — chat-sidebar + Markdown or server-side `.docx` XML rewrites both fail the moment counterparties open the file in Word and expect intact numbering, tables, styles, and individually accept/reject-able margin redlines.

The note below distills the eight hardest problems they hit, with the exact measurements that make each one reusable knowledge for anyone embedding a large Emscripten/Embind module. See [libreoffice-wasm-electron-architecture.excalidraw](libreoffice-wasm-electron-architecture.svg) for the component layout.

## 1. The ~40% CPU tax hidden inside Embind `ASSERTIONS`

Latency traces showed trivial operations burning CPU: reading UI state took 114 ms, writing one spreadsheet cell 127 ms, saving a 3.3 MB `.docx` **11.5 s**. The culprit was not the layout engine — the stock `soffice.js` glue was built with Embind `ASSERTIONS` enabled. Every time a C++ smart pointer crossed into JS, `attachFinalizer` constructed `new Error()`, called `captureStackTrace`, and materialized `.stack` purely to print a "leaked C++ instance" warning on GC. That stack capture alone accounted for **~40% of worker CPU**.

Fix: strip the stack-trace capture at asset-fetch time (keeping the actual `FinalizationRegistry` cleanup) in `desktop/scripts/lowa-js-patches.js`:

| Operation (real engine, same fixture) | Before | After |
| --- | --- | --- |
| `get_ui_state` | 114 ms | 28 ms |
| Read slide / page | 110 ms | 16 ms |
| Write Calc cell | 127 ms | 17 ms |
| First save of `article.docx` | 11.5 s | 3.6 s |

Lesson: **profile the JS glue boundary before touching C++** when embedding a large Emscripten/Embind module.

## 2. The 1 GB WASM heap ceiling and silent OOM freezes

Soak testing with a 150-page redlined contract: autosave leaked ~10 MB per cycle; after ~30 cycles the engine hit its **1 GB WASM heap ceiling** and aborted — leaving the `<canvas>` frozen on the last rendered frame so it *looked* editable while every save failed. Three distinct leak layers:

1. **V8 GC laziness in a tiny worker heap.** `zetajs` releases C++ UNO proxies through `FinalizationRegistry`, but the JS heap is tiny compared to the linear WASM memory behind those proxies, so V8 had no reason to run GC. Fix: explicit `zetajs.release()` on superseded paragraph index arrays once no UNO command is in flight.
2. **Thrashing indexes across revision views.** Reading final text temporarily toggles the margin view and back; clearing the paragraph index on every toggle multiplied native allocations. Fix: view-keyed parked indexes (`parkedParaIndexes`) that stay valid while `reviewRevision` is unchanged.
3. **Unreclaimable native LibreOffice memory.** Iterating paragraphs via `nextElement` leaked ~0.9 KB per paragraph; each `load_document` retained ~22 MB of native state.

Because you cannot patch away every allocator edge in a 20-million-line C++ office suite, they added a **non-allocating high-watermark heap probe** (`get_engine_heap` — never probing via `malloc`). After a clean save, when idle and not mid-IME-composition, if heap crosses the threshold (`recycleAt: 0.7`) the host silently swaps in a fresh WASM engine instance and restores the exact cursor position via `get_view_position` / `restore_view_position`.

## 3. Keeping cold starts fast without burning 4.5 GB of RAM

A fresh LibreOffice WASM instance boots in ~2.9–3.1 s. Each live instance carries roughly **1.3–1.6 GiB of working set**, so a pre-warmed spare beside one open document pushed total Electron RSS to **4,466 MiB** on 8/16 GB laptops. Two fixes:

- **Conditional spare policy:** on machines with &lt; 32 GiB RAM, pre-warm a spare only when *zero* documents are open (first document opens hot), drop it once one document is active, spin up again for a second. Measured RSS: one open document **4,466 → 3,046 MiB**; returning from two to one **4,146 → 2,172 MiB**. Trade-off: the second simultaneous document opens cold (615 ms → 2,875 ms).
- **Recycle borrowed preview engines:** spacebar slide previews used to discard their borrowed engine, forcing a 3.1 s cold start on the next open. Now `releaseLibreHiddenInstance(..., { recycle: true })` clears state with `load_document({ blank: true })` (note: empty bytes do *not* clear the current document — an explicit blank reset is required) and returns the hot instance to the pool; subsequent opens land at **0.43–0.47 s**.

## 4. Dragging a window between a Retina display and a 1× monitor

Dragging the desktop window from a 2× MacBook display to a 1× external monitor made the page zoom in, shift right, and clip the right margin permanently — resizing never fixed it. Root cause: **Qt for WebAssembly re-reads `emscripten_get_device_pixel_ratio()` on every relayout, while LibreOffice locked its layout scaling factor at engine startup**. Once the two diverged, coordinates and rulers never agreed again.

Fix: five lines of inline JS at the top of `editor.html` (before `editor-main.js` loads) that pin `window.devicePixelRatio` to its startup value for the lifetime of that guest frame. Regression-tested by simulating a 2 → 1 DPR switch over CDP across Writer, Calc, and Impress.

## 5. Why naive diffing breaks legal redlines (`70% → 30%` reads as `730%`)

In Word/Writer, calling `range.setString(newText)` with `RecordChanges = true` produces a brute-force **whole-paragraph delete + whole-paragraph insert**. Changing one date inside a 600-character clause yields a wall of strikethrough that lawyers refuse to review. Their worker (`frontend/src/zetaoffice/public/office_thread.js`) computes minimal edits right next to the UNO engine — never in a backend/middle layer, where whitespace normalization would shift offsets:

1. **Myers O((N + M) · D) instead of LCS DP.** The first prototype used LCS DP with a 500×500 cell cap (250,000 ops), falling back to whole-block replacement above it — so two changed words in a 1,000-character clause collapsed into a full rewrite. Myers scales with edit distance *D*, so a two-word change yields exactly two surgical hunks.
2. **Atomic numeric tokens.** Character-level diffing turns `70% → 30%` into delete "7", insert "3" — the inline redline renders as `730%`, a dangerous visual bug in contracts. A `numericTokenEdits()` pass expands any edit touching digits (Arabic, full-width, Chinese numerals, `%`, `‰`, separators) to the full numeric token.
3. **Single-character coincidence coalescing.** Two hunks separated by one accidentally shared character (common in Chinese: `的`, `方`) merge into one readable replacement; gaps of two or more stay separate.
4. **Right-to-left application inside `lockModel` / `unlockModel`.** Hunks sorted descending by offset and applied right-to-left inside a single lock barrier — left-to-right would invalidate every subsequent offset, and omitting the lock forces a full relayout plus JS `Modify` event per hunk.

## 6. Anchors, not character offsets — and the `w:date` timezone trap

Locating edits by JS `indexOf` offsets into extracted plain text failed systematically: page breaks, hidden runs, table cells, and deleted redline text do not map 1:1 between plain text and UNO `XTextRange`. Their **anchor-first contract** (`docs/AI_EDITOR_PRIMITIVES.md`) instead:

- `find_text_locations` returns opaque bookmark anchors (`anchorId`) with surrounding context (`contextBefore` / `contextAfter`).
- Every AI read runs inside `runAgentCommandInMarginView` so deleted redline text is excluded from the active body stream — this prevents the classic Tika bug where a tracked edit `7 → 15` extracts as `"715 days"` (they also wrote a dedicated OOXML pre-pass, `DocxPendingRevisionText`, for backend extraction).
- Before replacing at an anchor, `outsideAnchorEcho` checks whether the model echoed surrounding unchanged text from the same paragraph inside `newText` (a common LLM failure that duplicates half a clause) and rejects the write cleanly.

An 8-document real-engine round-trip guard (`npm run test:lowa-revision-roundtrip`) — export every fixture and compare all `w:ins`, `w:del`, move ranges, `w:rPrChange`, `w:pPrChange`, comments, and accept-all/reject-all text — caught two subtle OOXML pitfalls:

- **`w:date` local-time convention:** despite ending in a literal `Z`, Microsoft Word writes `w:date` in the author's *local wall-clock time* (true UTC lives separately in Word 365's `w16du:dateUtc`, MS-DOCX §2.12.2.1). Converting `w:date` to UTC shifts timestamps by an entire timezone when opened in Word.
- **The 4,107-redline autosave cliff:** a move-range bookmark repair helper enumerated every redline on every save (2–7 ms per redline in WASM → ~10 s wasted per autosave). Caching a monotonic `(model, redlineCount, epoch)` invariant cut that document's save from **11.7 s to ~1 s**.

## 7. Letting Claude Code, Cursor, and Codex edit `.docx` safely over local MCP

With a reliable native redline engine on localhost, the built-in chat panel is no longer the only consumer. v0.93 exposes a **loopback-only MCP server** (`http://127.0.0.1:5269/mcp`, plus a zero-dependency stdio bridge in `tools/mcp-stdio-bridge/bridge.mjs` for Claude Desktop and stdio-only clients). The write tool is deliberately **proposal-only**:

```text
propose_revision(fileId, baseVersion, edits: [{ find, replace, reason }])
```

Three design invariants make it safe for real work:

1. **Zero silent overwrites.** `propose_revision` never mutates the `.docx`. It checks `baseVersion` against the file's current version and verifies upfront that every `find` matches *exactly one* location in sequential order; any missing or ambiguous match rejects the entire batch with line-by-line diagnostics.
2. **Explicit human gate, then native redlines.** Accepted proposals apply all-or-nothing as character-level `w:ins` / `w:del` tracked changes — every individual change stays reviewable inside the document and in Microsoft Word.
3. **Client attribution and security boundaries.** The bridge forwards `clientInfo.name` from MCP `initialize` so redlines are signed with the originating client (e.g. `Claude Code · MCP`) and counted as AI edits. The server enforces constant-time bearer verification (`SHA-256` stored), refuses any request carrying an `Origin` header (blocking browser-based cross-origin attacks), caps payloads at 4 MB, and binds strictly to loopback.

## 8. Try it or inspect the code

Everything is open source under **AGPL-3.0-or-later** ([github.com/AI-WorkDeck/aiworkdeck](https://github.com/AI-WorkDeck/aiworkdeck)). Self-contained local demo (no account, no model key):

```bash
docker run --rm -p 127.0.0.1:8080:8080 ghcr.io/ai-workdeck/aiworkdeck-demo:latest
# or build locally:
docker compose -f demo/compose.yml up --build
```

Key code pointers: worker redline diff & UNO primitives in `frontend/src/zetaoffice/public/office_thread.js`; engine pool & heap recycling in `frontend/src/composables/librePool.js`; the Embind patch in `desktop/scripts/lowa-js-patches.js`; revision round-trip guard in `frontend/tests/lowa-e2e/_revision-structure.mjs`; MCP stdio bridge in `tools/mcp-stdio-bridge/bridge.mjs`.

## Key takeaways

- When embedding a large Emscripten/Embind module, **profile the JS glue boundary first** — Embind `ASSERTIONS` stack-capture cost ~40% of worker CPU here.
- WASM linear memory has hard ceilings (1 GB): build an explicit high-watermark probe and a silent engine-recycle path instead of debugging every native leak in a 20M-line suite.
- Memory pools for heavyweight WASM engines need **conditional** spares — one spare is ~1.3–1.6 GiB; gate the pool on system RAM and open-document count.
- Pin `window.devicePixelRatio` when mixing Qt-WASM relayouts with an engine that caches its DPI at startup.
- For tracked-changes diffing: Myers over LCS DP, **atomic numeric tokens**, single-char coincidence coalescing, right-to-left application under a model lock — and locate edits by anchors, never plain-text offsets.
- `w:date` in OOXML is local wall-clock time despite the trailing `Z`; true UTC is `w16du:dateUtc`.
- A proposal-only MCP write tool with base-version checks, unique-match verification, loopback binding, and `Origin` rejection is a workable safety model for letting coding agents edit real documents.

## Related notes

- [MCP protocol era: the silent downgrade](../../developertoolspractices/mcp/explanation-mcp-protocol-era-silent-downgrade-2026-07-28.md)
- [AWS Strands Stash: context as files](../../developertoolspractices/localaiagents/explanation-aws-strands-stash-context-filesystem.md)

## References

- [Running LibreOffice WASM Inside Electron — and Turning LLM Edits into Character-Level Word Tracked Changes (AI WorkDeck, source article)](https://dev.to/zeweihan/running-libreoffice-wasm-inside-electron-and-turning-llm-edits-into-character-level-word-tracked-1bc5)
- [AI WorkDeck repository](https://github.com/AI-WorkDeck/aiworkdeck)
- [MCP server quickstart (repo docs)](https://github.com/AI-WorkDeck/aiworkdeck/blob/master/docs/mcp-server.md)
- [Editor primitives contract (repo docs)](https://github.com/AI-WorkDeck/aiworkdeck/blob/master/docs/AI_EDITOR_PRIMITIVES.md)

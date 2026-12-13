---
title: 'Why Vision Models Need OCR Tools: Word Bounding Boxes as Ground Truth for
  Agent Tasks'
diataxis: Explanation
domain: developer-tools-practices
topic: mcp
source: DEV.to Tech News
source_url: https://dev.to/aiengine/ocr-mcp-server-let-an-ai-agent-read-scans-and-locate-every-word-257i
date: 2026-12-06
keywords:
- knowledge-base
- mcp
- developer-tools-practices
- explanations
---
# Why Vision Models Need OCR Tools: Word Bounding Boxes as Ground Truth for Agent Tasks

Modern multimodal models can read a scanned page and answer questions about it with or without an OCR tool. A controlled comparison (6 Dec 2026, Claude Code with Sonnet 5.5, headless, four runs each side) shows where the tool earns its keep: **tasks that need to know *where* the words are**, not just *what* they say.

## The generalizable principle

> When an agent task depends on **precise spatial ground truth** (highlighting, redaction, form-filling, annotation), give it a tool that returns coordinates — do not let it estimate positions by looking.

Reading comprehension is not the bottleneck; **localization** is. A model can find all six dollar amounts on a page by eye and still place a box that leaves a fifth of one amount uncovered. For a highlight, 80% coverage is readable. For a redaction it is a data leak: the uncovered part of the number is still on the page.

## The benchmark setup

Task: on a scanned 1890 court-opinion page (`page51.jpg`, 611×1098), find every dollar amount written with a `$` sign, then save a marked PNG (semi-transparent yellow box over each amount) and a `boxes.json` with one `[x0, y0, x1, y1]` box per amount in original-image pixels. Both arms could read/write files and run Python with Pillow — nothing else. Each box measured against the true position.

| Metric | Without the tool | With `extract_text` |
| --- | --- | --- |
| Amounts found | 6/6, 6/6 | 6/6, 6/6 |
| Worst amount covered | **80%, 93%** | **100%, 100%** |
| Agent steps | 24, 31 | 12, 14 |
| Time | 52 s, 63 s | 23 s, 38 s |
| Output tokens | 5,746, 7,926 | 2,387, 3,605 |

Both arms found all six amounts. Without the tool the agent placed boxes by **drawing grids and crops and looking again** — an expensive search that still failed on `$7,000`. With the tool: one call, merge each `$` with the number after it, draw the boxes. Tool runs cost about **35% less**. Deterministic bonus: word positions give the **same boxes on every run**; eyeballed boxes do not.

## The tool contract that made the difference

The MCP server exposes two tools that call an OCR API ([AI Engine MCP server, open source](https://github.com/ai-engine-dev/api-examples/tree/master/mcp-server)):

- `extract_text(image, include_words)` — page text; with `include_words=True`, **every word comes with four corner points in pixels**:

```json
{"text": "$", "box": [{"x": 321, "y": 137}, {"x": 330, "y": 137}, {"x": 330, "y": 155}, {"x": 321, "y": 155}]},
{"text": "175,000", "box": [{"x": 332, "y": 137}, {"x": 397, "y": 137}, {"x": 397, "y": 155}, {"x": 332, "y": 155}]}
```

- `extract_pdf_text(pdf_path, first_page, last_page)` — text per page, **10 pages per call**, returning `next_first_page` when the file has more (page-window pagination keeps tool results inside context; on a 62-page scan the agent called it 7 times and correctly separated the printed page number 43 from PDF page 51).

Install in Claude Code:

```bash
claude mcp add ai-engine -e RAPIDAPI_KEY=*** -- \
  uvx --from "git+https://github.com/ai-engine-dev/api-examples#subdirectory=mcp-server" ai-engine-mcp
```

## Design rules for agent tool authors

1. **Return coordinates, not just text**, whenever downstream tasks may mark, crop, or redact. Four corner points per word beat a per-line box.
2. **Paginate tool output** (10 pages per call + `next_first_page`) so large documents stream instead of overflowing context.
3. **Measure with repeated headless runs** (here 2+2) and score against ground truth — "found 6/6" hides the failure that mattered (coverage of the worst box).
4. Watch the vendor dimension: this benchmark was run by the tool's own authors on their own API — treat the exact numbers as indicative, the *pattern* (tools beat perceptual estimation for localization) as the transferable result.

## Related notes

- [[explanation-tool-descriptions-are-the-contract]] — tool schemas as the agent contract
- [[explanation-mcp-context-tax-tool-schema-tokens]] — tool result size and the context tax

## References

- **Original article (DEV.to):** [OCR MCP Server: Let an AI Agent Read Scans and Locate Every Word](https://dev.to/aiengine/ocr-mcp-server-let-an-ai-agent-read-scans-and-locate-every-word-257i)
- **MCP server source:** [ai-engine-dev/api-examples — mcp-server](https://github.com/ai-engine-dev/api-examples/tree/master/mcp-server)

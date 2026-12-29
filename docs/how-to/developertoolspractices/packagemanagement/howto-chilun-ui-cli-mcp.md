---
title: Install Chilun UI Components with CLI and MCP
diataxis: How-to Guide
domain: developer-tools-practices
topic: package-management
source: DEV.to Tech News
source_url: https://dev.to/yawen_jiao/i-open-sourced-chilun-ui-11997-live-reactcss-ui-assets-with-llm-prompts-cli-mcp-server-3k4g
date: 2026-12-28
keywords:
- knowledge-base
- package-management
- developer-tools-practices
- how-to
---
# Chilun UI CLI and MCP setup

Chilun UI is a source-reported React/TypeScript component catalog with live previews, TSX source, CSS, LLM prompts, a CLI, and a stdio MCP server. The repository and release article were cross-checked on 2026-12-28; catalog counts and individual asset quality were not independently audited.

## CLI workflow

With Node.js and `npx` available:

```bash
# Initialize chilun.json and the cn() helper
npx chilun-ui init

# Search free open-source components
npx chilun-ui search border

# Install component TSX and companion CSS keyframes
npx chilun-ui add border-beam marquee animated-theme-toggler

# Print the structured English LLM prompt
npx chilun-ui prompt border-beam --en
```

The source targets React 19, TypeScript, Tailwind CSS v4, and Motion. Review generated TSX, CSS, and licenses before committing them.

## MCP workflow

For Claude Code / Codex CLI:

```bash
claude mcp add chilun-ui -- npx -y chilun-ui-mcp
```

For Cursor, Antigravity, Windsurf, Claude Desktop, or similar clients, use this JSON configuration shape:

```json
{
  "mcpServers": {
    "chilun-ui": {
      "command": "npx",
      "args": ["-y", "chilun-ui-mcp"]
    }
  }
}
```

The repository describes five tools: `search_ui_components`, `list_component_categories`, `get_component_prompt`, `get_component_source`, and `check_license_status`. The repository says `search_ui_components` supports bilingual keyword, category, and free/Pro filters, while `get_component_source` returns TSX, companion CSS keyframes, usage examples, and dependencies. It also says the free tier includes 120 core components and Pro/enterprise keys unlock the remaining assets; verify entitlement before relying on a specific asset.

## Verified repository details

The GitHub README states Node.js `>= 18` (recommended 20+) and documents `npx chilun-ui list --free`, `npx chilun-ui activate ...`, and the optional `CHILUN_LICENSE_KEY` environment variable. It describes 120 core components as permanently free and 50 Pro extension micro-widgets, dynamic data charts, and AI-exclusive components as licensed. It also gives VS Code/Copilot MCP configuration using `type: stdio`. These are repository-reported capabilities; the 11,997 asset count and individual component quality were not independently audited.

## References

- [Original release and setup commands](https://dev.to/yawen_jiao/i-open-sourced-chilun-ui-11997-live-reactcss-ui-assets-with-llm-prompts-cli-mcp-server-3k4g)
- [GitHub repository](https://github.com/chilunlab/chilun-ui)
- [Live workbench](https://ui.chilunlab.com)

## Grounding
Cross-checked on 2026-12-28 against the GitHub README and DEV.to release article. No installation or live MCP call was executed.

---
title: Use Spring Tools 5.5 diagnostics from coding agents
diataxis: How-to Guide
domain: developer-tools-practices
topic: ai-coding-agents
source: Spring Blog
source_url: https://spring.io/blog/2026/12/17/spring-tools-for-all-your-agents/
date: '2026-12-17'
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- how-to
---
# Use Spring Tools 5.5 diagnostics from coding agents

Spring Tools **5.5** and agent plugin **2.5.0** expose Spring application metadata to coding agents. The standalone plugin starts a Spring Boot language server; the agent communicates with it through **MCP over standard input/output**. The server resolves the Maven or Gradle classpath and indexes class and annotation metadata with **Jandex**, allowing queries about beans, request mappings, configuration, and diagnostics before application startup.

The release supports Claude Code, GitHub Copilot CLI, Codex CLI, and OpenCode 2. The following procedure uses the commands published in the Spring article; it was not run against a local Spring project during this research pass.

## 1. Check prerequisites

- Java **25 or later** for the language server.
- Node.js **22 or later** on `PATH` for the launcher.
- A Maven or Gradle project.
- The Spring Tools agent plugin release **v2.5.0**.

## 2. Install the plugin for your agent

### Claude Code

```bash
claude plugin marketplace add https://cdn.spring.io/spring-tools/release/claude-plugins/marketplace.json
claude plugin install spring-tools@spring-tools-marketplace
```

Open a fresh Claude Code session at the project root and check the connection with `/mcp`.

### GitHub Copilot CLI

Keep the plugin checkout outside the application workspace:

```bash
git clone --depth 1 --branch v2.5.0 https://github.com/spring-projects/spring-tools.git
copilot plugin marketplace add ./spring-tools/agent-plugins
copilot plugin install spring-tools@spring-tools-local
```

Do not move the checkout: Copilot CLI loads the plugin from that directory.

### Codex CLI

```bash
codex plugin marketplace add spring-projects/spring-tools --ref v2.5.0
codex plugin add spring-tools@spring-tools-local
```

For Codex, disable the bundled MCP entry in `.codex/config.toml` and point a local stdio server at the `launcher.js` path printed by the install command. Set `SPRING_TOOLS_PROJECT_DIR` to the Spring project's absolute path, restart Codex, and verify with `/mcp`. The plugin README contains the complete workspace configuration.

## 3. Validate configuration before startup

Use the article's demo repository to try read-only diagnostics:

```bash
git clone --branch main https://github.com/patbaumgartner/spring-tools-for-coding-agents-spring.io.git
cd spring-tools-for-coding-agents-spring.io
```

Ask the agent to call `getProjectList` and then `getProjectDiagnostics`. Wait for indexing to finish; a project appearing in the list does not mean its index is complete.

Concrete checks demonstrated by the article:

| Deliberate demo defect | Diagnostic | What it teaches |
| --- | --- | --- |
| `server.port=not-a-number` | `PROP_VALUE_TYPE_MISMATCH` | Classpath metadata can validate a property type while the app is stopped |
| `server.servlet.context-pth=/greeting` | `PROP_UNKNOWN_PROPERTY` | The suggested key is `server.servlet.context-path` |
| Cron hour `25` | `CRON_FIELD` | The language server can validate the six-field cron expression |

Diagnostics use **zero-based** source coordinates. For example, `startLine: 1` refers to the second line of a file. Do not copy the typo `context-pth` into a real configuration; it is only a test fixture.

A useful read-only prompt is:

```text
Use Spring Tools to validate the project. Show all diagnostic codes and locations, but do not change anything. If indexing is still running, wait and rerun diagnostics before reporting.
```

## 4. Track structural changes

Spring Tools also exposes logical-structure tools such as `getLogicalStructure`, `captureLogicalStructureBaseline`, and `getLogicalStructureChanges`. Capture a baseline before a refactoring, then compare the indexed structure after the edit. `includeUnchanged: true` includes unchanged nodes. The article also documents `boot-java.structure.git-baseline-enabled=true` in `.claude/spring-tools.properties` for a Git-commit baseline.

## 5. Handle indexing and trust boundaries

- Give the index time to catch up after edits, checkouts, or moves before querying again.
- The file watcher switches off above the default threshold of **20,000 directories**. `SPRING_TOOLS_LS_WATCH=false` disables it explicitly.
- The language server runs locally, but it can use the network to resolve dependencies, look up support dates, and create projects. The agent may forward tool results to its model provider; review that data flow before using it with confidential source code.

![Diagram 1 — howto-spring-tools-5-5-agent-plugin](howto-spring-tools-5-5-agent-plugin-excalidraw-1.svg)

## References

- [RSS article: Spring Tools for coding agents](https://spring.io/blog/2026/12/17/spring-tools-for-all-your-agents/)
- [Spring Tools cross-host support change, PR 2069](https://github.com/spring-projects/spring-tools/pull/2069)
- [Spring Tools agent plugin README](https://github.com/spring-projects/spring-tools/blob/main/agent-plugins/spring-tools/README.md)
- [Demo repository used by the article](https://github.com/patbaumgartner/spring-tools-for-coding-agents-spring.io)

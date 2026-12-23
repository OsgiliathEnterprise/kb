---
title: Configure VS Code 1.151 background agents and Apple containers
diataxis: How-to Guide
domain: developer-tools-practices
topic: ai-coding-agents
source: Developpez
source_url: https://visualstudio.developpez.com/actu/390387/Microsoft-annonce-Visual-Studio-Code-1-151-avec-la-disponibilite-generale-des-environnements-GitHub-des-automatisations-en-arriere-plan-pour-les-agents-IA-et-la-prise-en-charge-d-Apple-Container/
date: '2026-12-22'
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- how-to
---
# Configure VS Code 1.151 background agents and Apple containers

VS Code **1.151** (Stable, December 15, 2026) adds several agent-host controls. The RSS article from Developpez summarizes the release; the official update page provides the settings and limitations below. The page also identifies **1.151.1** as a security update.

These are release-note settings, not a claim that they were executed in a local VS Code installation.

## 1. Run scheduled automations without connected clients

For automations on a machine shared as a GitHub environment, enable `chat.automations.githubEnvironments.enabled` on both computers. It is off by default. Add the host folder from the client in the new session view to manage its automations.

For scheduled automations that must continue after all clients disconnect, enable `chat.automations.runInBackground`. VS Code starts a host with `code agent host` to handle the scheduled tasks. The host continues only while the computer remains awake and operational; disconnecting a client does not put the host to sleep for you.

```text
chat.automations.githubEnvironments.enabled = true  # GitHub environment automations; off by default
chat.automations.runInBackground = true              # scheduled tasks without connected clients
```

Verify the behavior by scheduling a harmless task, disconnecting every client, and checking that the host remains awake and the task runs.

## 2. Try Apple Container for Dev Containers (experimental)

On an **Apple silicon Mac running macOS 26 or later**, choose Apple's `container` CLI instead of Docker for Dev Containers in the Agents window:

1. Run the **Agents: Install Apple Container** command.
2. Enable `chat.agentHost.devContainer.appleContainer.enabled`.
3. Set `chat.agentHost.devContainer.containerEngine` to the Apple container engine.

Apple Container does not support Docker Compose configurations or terminal sandboxing. Treat this as an experimental compatibility path, not a drop-in replacement for every Docker-based workflow.

## 3. Other useful 1.151 switches

| Setting | Purpose | Release status |
| --- | --- | --- |
| `chat.agentHost.handoffs.enabled` | Define handoffs between custom agents in an Agent Host session | Experimental; off by default |
| `markdown.editor.insertActions.enabled` | Insert tables, code blocks, and Mermaid diagrams from the editor gutter | Editor feature |
| `markdown-mermaid.interactiveEditing.enabled` | Edit Mermaid flowcharts directly in the Markdown editor | Experimental |
| `chat.copilot.programmaticToolCalling.enabled` | Let Copilot chain tool calls with a short restricted JavaScript program | Preview; off by default |

## 4. Check upgrade impact

VS Code **1.150** is the last release for macOS Ventura 13, macOS Sonoma 14, and 32-bit ARM Linux. Plan the 1.151 upgrade and the 1.151.1 security update together with that platform support boundary.

![Diagram 1 — howto-vscode-1-151-agent-automations](howto-vscode-1-151-agent-automations-excalidraw-1.svg)

## References

- [RSS article: Microsoft announces Visual Studio Code 1.151](https://visualstudio.developpez.com/actu/390387/Microsoft-annonce-Visual-Studio-Code-1-151-avec-la-disponibilite-generale-des-environnements-GitHub-des-automatisations-en-arriere-plan-pour-les-agents-IA-et-la-prise-en-charge-d-Apple-Container/)
- [Official Visual Studio Code 1.151 update](https://code.visualstudio.com/updates/v1_151/)
- [VS Code automations documentation](https://code.visualstudio.com/docs/agents/run/automations)
- [VS Code Dev Containers documentation](https://code.visualstudio.com/docs/agents/run/dev-containers)

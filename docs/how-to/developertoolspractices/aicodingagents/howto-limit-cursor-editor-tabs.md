---
title: Limit Cursor Editor Tabs Opened by Coding Agents
diataxis: How-to Guide
domain: developer-tools-practices
topic: ai-coding-agents
source: DEV.to Tech News
source_url: https://dev.to/concentrationcode/cursor-opens-too-many-files-how-to-keep-your-tabs-under-control-493g
date: '2026-12-29'
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- how-to
---
# Limit Cursor Editor Tabs Opened by Coding Agents

Cursor can open many files while an agent makes a change. There is no reliable official setting that prevents every agent-initiated file opening, but VS Code-compatible editor limits can bound the resulting tab count.

## Configure the editor limit

Open the Command Palette with `Ctrl+Shift+P` on Windows or `Cmd+Shift+P` on macOS, choose **Preferences: Open User Settings (JSON)**, and add:

```json
{
  "workbench.editor.limit.enabled": true,
  "workbench.editor.limit.value": 5,
  "workbench.editor.limit.perEditorGroup": true,
  "workbench.editor.pinnedTabsOnSeparateRow": true
}
```

- `workbench.editor.limit.enabled` activates the tab limit.
- `workbench.editor.limit.value` sets the maximum, here five.
- `workbench.editor.limit.perEditorGroup` applies the limit independently to split editor groups; omit it for one window-wide limit.
- `workbench.editor.pinnedTabsOnSeparateRow` keeps pinned files visible in their own row.

The limit closes the least-recently-used saved tabs when new ones open. It does not close pinned tabs or files with unsaved changes.

## Keep important work

Pin files you always need, then use **Close Saved** on a tab after reviewing the agent's changes. That closes saved files in the group while preserving pinned and unsaved files.

Cursor 3 can place agent chats in editor tabs, and user reports indicate those chats may count toward the same limit. If chats disappear, raise the limit or pin the active chat. Because agent-tab behavior has changed between versions, verify the setting on your installed Cursor release rather than assuming it prevents auto-opening files.

## References

- [DEV.to article: controlling Cursor editor tabs](https://dev.to/concentrationcode/cursor-opens-too-many-files-how-to-keep-your-tabs-under-control-493g)
- [Cursor forum discussion about agent-initiated file opening](https://forum.cursor.com/t/add-setting-to-control-auto-opening-of-files-when-agent-makes-changes/146979)
- [VS Code settings reference](https://code.visualstudio.com/docs/configure/settings)
- [VS Code `editorsObserver.ts` implementation](https://github.com/microsoft/vscode/blob/main/src/vs/workbench/browser/parts/editor/editorsObserver.ts)
- [Cursor forum report about agent tabs and editor limits](https://forum.cursor.com/t/agent-tabs-share-workbench-editor-limit-25-and-ignore-agents-max-tab-count-5-closed-tabs-still-restore-and-accumulate-where-does-the-bug-appear-cursor-ide-agent-tabs-editor-tabs/171478)

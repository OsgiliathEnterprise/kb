---
title: Automate PowerToys Workspaces with the 0.103 CLI
diataxis: How-to Guide
domain: developer-tools-practices
topic: workflow-automation
source: Developpez
source_url: https://windows.developpez.com/actu/390509/Microsoft-annonce-l-ensemble-d-utilitaires-systeme-PowerToys-0-103-apportant-une-amelioration-de-la-fiabilite-un-menu-de-la-barre-d-etat-de-la-palette-de-commandes-et-la-fonction-Coller-au-format-JPG/
date: '2026-12-25'
keywords:
- knowledge-base
- workflow-automation
- developer-tools-practices
- how-to
---
# Automate PowerToys Workspaces with the 0.103 CLI

PowerToys 0.103 adds `PowerToys.Workspaces.CLI.exe`, allowing saved workspaces to be listed and launched from a terminal or script. The release also moves much of the suite to WinUI 3, bases it on .NET 11, and loads only enabled utilities at startup.

## Workspaces CLI

List saved workspaces with their names and IDs:

```powershell
PowerToys.Workspaces.CLI.exe list
```

Inspect the applications and settings saved in one workspace:

```powershell
PowerToys.Workspaces.CLI.exe list --name "Morning setup" --details
```

Launch a workspace by name or ID:

```powershell
PowerToys.Workspaces.CLI.exe launch --name "Morning setup"
PowerToys.Workspaces.CLI.exe launch --id "{workspace-guid}"
```

Use `--json` with `list` or `launch` when a script needs machine-readable output. Workspace creation and modification remain in the editor; the CLI is for inspection and launch automation.

## Scripting checklist

1. Run `list --json` and inspect the returned IDs before automating a launch.
2. Prefer an ID captured from the editor or `list` output over a human-maintained name when names can change.
3. Check the CLI exit status and parse the JSON rather than relying on console text.
4. Test the launch in a non-production session first, especially when a workspace starts several applications.
5. Confirm the exact syntax against the official PowerToys 0.103 release notes for your installed version.

## Other technical changes in the release

- **Command Palette:** a system-tray menu can pin frequent commands and pages; the previous icon-click behavior remains configurable.
- **Advanced Paste:** images can be pasted as JPEG with a configurable quality setting. The article's contributor test reduced a 4000 × 3000 photo from about 13 MB as PNG to under 1 MB as JPG; that is one example, not a universal compression ratio.
- **Performance Monitor:** a new overview shows recent sparklines for CPU, memory, GPU, disk, network, and battery.
- **Reliability:** invalid command-line options are meant to produce clear errors instead of crashes, and numerous crash/freeze fixes are included.

This was a detailed release article rather than only a version bump, but the CLI examples should still be checked against the official Microsoft release notes before being embedded in production scripts.

## References

- [Developpez: PowerToys 0.103 release article](https://windows.developpez.com/actu/390509/Microsoft-annonce-l-ensemble-d-utilitaires-systeme-PowerToys-0-103-apportant-une-amelioration-de-la-fiabilite-un-menu-de-la-barre-d-etat-de-la-palette-de-commandes-et-la-fonction-Coller-au-format-JPG/)
- [Microsoft Command Line: PowerToys 0.103](https://devblogs.microsoft.com/commandline/powertoys-0-103-is-here-a-big-reliability-push-a-command-palette-tray-menu-and-paste-as-jpg/)

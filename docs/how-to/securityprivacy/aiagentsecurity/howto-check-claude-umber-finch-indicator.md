---
title: Check the Claude Desktop Umber Finch indicator without overclaiming
diataxis: How-to Guide
domain: security-privacy
topic: ai-agent-security
source: 'GitHub: LayoutXML/Umber-Finch-check'
source_url: https://github.com/LayoutXML/Umber-Finch-check
date: '2026-12-29'
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- how-to
---
# Check the Claude Desktop Umber Finch indicator without overclaiming

The Umber-Finch-check repository provides a local Python script that inspects records Claude Desktop saved on your computer. It looks for evidence that a hidden device-check module started and how far the check progressed. The project is not affiliated with Anthropic.

The version and module behavior below are **reported by the repository**, based largely on static reading of six macOS builds. They are not a fresh independent verification of every Claude release or of user reports.

## Run the checker carefully

Download `umber_finch_check.py`, read it, and use Python 3.9 or newer:

```bash
python3 -m unittest
python3 umber_finch_check.py
```

The tests use synthetic files. The script says it only reads files and does not use the network. As with any third-party security script, review the code before running it on real logs.

## Versions to treat as affected

The repository says the module shipped between December 15 and 28, 2026 in these series:

- `19.28495.x`
- `19.39161.0` through `19.39161.7`
- `19.56994.x`
- `20.3155.0` and `20.3155.1`

It says the module was removed in `19.39161.8` and `20.3155.2`. **Having an affected version does not prove that the check ran.** Minor builds not individually inspected are also a limitation.

The app's data folders are:

| OS | Folder |
| --- | --- |
| macOS | `~/Library/Application Support/Claude` |
| Windows | `%LOCALAPPDATA%\Claude-Data` or `%APPDATA%\Claude`, depending on version |
| Linux | `~/.config/Claude` |

## Interpret the traces

| Trace | When it is written | Repository's interpretation |
| --- | --- | --- |
| `umber-finch.json` | Just before the first server request, if the check is enabled for the account | Started |
| `[umber-finch] worker forked` in logs | When the module starts, which requires a server key | Activated |
| `umber-finch-2.json` | At Apple attestation, after the server sends a key; macOS | Activated |
| `umber-finch-3.json` | After the server accepts a report | Ran |

The module's only starter is behind a server-key check. The third record is saved only after the final request succeeds. The app also keeps the last remote-switch value `4002574122` in `fcache`; that value is informational, is overwritten, and does not by itself establish historical execution.

## What a negative result cannot prove

- No trace is **not proof** that nothing happened. Logs can rotate and records can be deleted.
- The server does not always request the values in the second and third records, so a missing file does not rule out a report.
- Other Claude helpers can emit the same `worker forked` line. Compare affected-version coverage and timing before drawing a conclusion.
- The script cannot tell what was in a report.
- The author did not run the old apps or observe record creation; the trace meanings come from reading code. Windows and Linux folders were also not tested by the author.
- Some user reports were not independently verified by the author.

If records are found, remove usernames from paths before sharing output. **Do not post the record files themselves**: they can contain keys and a hash of the account ID.

## References

- [Umber-Finch-check repository, usage, traces, and limitations](https://github.com/LayoutXML/Umber-Finch-check)
- [LiteLoaderCC device-check report cited by the repository](https://github.com/LiteLoaderCC/claude-risk-control-report)
- [Detailed LiteLoaderCC conclusions cited by the repository](https://github.com/LiteLoaderCC/LiteloaderCC/blob/main/docs/device-check-umber-finch-conclusions.md)
- [User report discussed in the repository's limitations](https://github.com/LayoutXML/Umber-Finch-check/issues/2)

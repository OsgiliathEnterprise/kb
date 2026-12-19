---
title: Auto-Approve Permission Tables vs Real Runtime Boundaries in Desktop AI Agents
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: DEV.to Tech News
source_url: https://dev.to/krish_verma_77e28d3fd63ca/how-i-built-auto-mode-for-my-desktop-ai-companion-5-tools-run-free-2-always-ask-and-a-regex-434h
date: 2026-12-09
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# Auto-Approve Permission Tables vs Real Runtime Boundaries in Desktop AI Agents

A desktop AI companion that asks before every edit is useless; one that never asks is dangerous. The Ankita AI write-up (open source, MIT) shows a compact three-mode permission design — and then honestly documents why its shell guard is **a spell-checker wearing a security costume**. The split is the useful lesson: *decision layer* (what to ask) vs *enforcement layer* (what is physically allowed), and what happens when one of them has no enforcement layer.

## The permission decision is a table, not a model

Three modes in one shared module (`desktop/shared/permissions.mjs`, used by engine, tools, settings UI, and renderer so no component can disagree about what a mode means):

- **ask** — every mutating action prompts.
- **auto** — workspace file edits and safe workspace commands run free; destructive, outside-workspace, device, and network actions still prompt.
- **full** — no approvals, no folder limits; explicit opt-in only.

Defaults are deliberately **asymmetric**: desktop defaults to `auto`, CLI callers default to `ask`, and an unset mode falls back to `ask` — never to `auto`. Precedence: per-teammate override > global default > platform default.

The whole policy is one ~35-line function, `permissionDecision()`, consulted before any approval-needing tool:

| Tool | auto-mode verdict |
| --- | --- |
| `write_file`, `edit_file`, `edit_lines`, `apply_patch`, `create_dir` | **allow** (5 workspace-write tools) |
| `delete_file`, `move_file` | **ask, always** — a delete is not an edit |
| `run_command` | allow **unless the command text names an absolute path outside the workspace** |
| `git` | allow (version control inside the workspace is workspace work) |
| anything unrecognized — browser, phone, computer-use, MCP | **ask** — default-deny posture |

Two structural details worth copying:

1. `full` **short-circuits** the table (returns `allow` before inspecting the tool) — the table is the auto-mode policy, not an invariant.
2. A `neverAutoApprove()` guard the table **cannot override**: today it protects the Composio connector's tier mutations. Principle: *a tool that can change approval settings must never be able to approve itself into a looser configuration* (the self-modifying-ACL class of bugs).

## The layer split that keeps the table small

The table **never inspects a file path**. `write_file` gets `allow` regardless of where it points, because containment lives in the tool itself: paths resolve against the workspace root with **realpath containment, symlinks included**, throwing `Path is outside the workspace boundary` on escape. Permission layer decides *whether to ask*; tool layer decides *whether the path is legal*. Because the decision function never reasons about `..` or symlinks, it stays 35 lines and stays testable (tests include: delete in auto mode → asks → denied → file still on disk).

## Why the shell guard is not a boundary

`run_command` has **no tool layer to fall back on** — a shell command is a string. The only barrier is `commandEscapesWorkspace()`: a regex that finds absolute paths in the command text and asks if any resolve outside the workspace. `cat /etc/passwd` → ask; `npm test` → free; **no workspace configured → returns true (fail closed, ask)**.

But the guard inspects the *text*, not the *effect*. Three trivially-circumventable classes:

- **Relative escape**: `cd ../../.. && rm -rf important-stuff` — the regex only matches absolute paths; `..` segments are invisible.
- **Environment expansion**: `cat $HOME/.ssh/id_ed25519` — expands to an out-of-workspace absolute path at runtime; nothing to match statically.
- **String building**: `p=/etc; cat $p/passwd` — the path never appears in the command at all.

So "safe workspace commands run without asking" really means "commands that *literally spell out* an outside absolute path ask first". The author's own conclusion: the honest fix is either a **real execution-time boundary** (run with the workspace as jail and deny absolute paths when the process *resolves* them — chroot/landlock/seatbelt-class containment, cwd lock, or syscall filter) or drop the pretence and **ask for every `run_command`**, like every other non-file capability already does. "The regex bought convenience; it did not buy a boundary."

## Generalizable rules for agent approval systems

1. **Textual scans of shell commands are UX, not security.** Anything defeated by `cd ..`, `$VAR`, or concatenation is a hint system. Security must live where paths are *resolved* or syscalls are *made*.
2. **Separate the ask-decision from the enforcement** and require every capability class to have a real enforcement layer; if a capability (shell) lacks one, its default verdict must be `ask`, not a heuristic `allow`.
3. **Fail closed on missing configuration** (no workspace → ask) and **fail closed on unknown tools** (unrecognized → ask).
4. **Asymmetric defaults**: the least-privileged context (CLI/automation) gets the strictest default; unset state means cautious.
5. **Exempt nothing that can widen its own exemption** — self-approval of permission changes must be impossible.
6. Distinguish destructive from additive: edits free, deletes/moves always ask.

![Auto-mode decision flow and the enforcement gap](agent-auto-mode-permission-flow.svg)

## References

- [How I built auto mode for my desktop AI companion (Krish Verma, DEV.to, Dec 2026)](https://dev.to/krish_verma_77e28d3fd63ca/how-i-built-auto-mode-for-my-desktop-ai-companion-5-tools-run-free-2-always-ask-and-a-regex-434h)
- [Ankita AI source (MIT)](https://github.com/akyourowngames/A.N.K.I.T.A)
- Related in this vault: [Audit a Coding Agent's Credential Reach & Sandbox](../../../how-to/securityprivacy/aiagentsecurity/howto-audit-coding-agent-credential-reach-sandbox.md), [Gemini CLI Issue-to-Shell Prompt Injection (CVE-2026-85259)](explanation-gemini-cli-issue-to-shell-prompt-injection-cve-2026-85259.md)

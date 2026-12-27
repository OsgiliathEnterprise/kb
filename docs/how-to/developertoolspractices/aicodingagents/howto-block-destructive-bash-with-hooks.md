---
title: Block destructive Bash commands with a corrected Claude Code PreToolUse hook
diataxis: How-to Guide
domain: developer-tools-practices
topic: ai-coding-agents
source: DEV.to Tech News
source_url: https://dev.to/shah_m/5-claude-code-hooks-that-stop-ai-from-running-destructive-commands-free-config-2833
date: '2026-12-26'
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- how-to
---
# Block destructive Bash commands with a corrected Claude Code PreToolUse hook

The article proposes a PreToolUse guard for force pushes, recursive deletion, and destructive SQL. Its shell script reads `${1:-}`, but official Claude Code documentation says command-hook input is JSON on stdin, including `tool_input.command`. The article's script should therefore not be used verbatim.

## Configure a corrected hook

Add this to the Claude Code settings:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "python3 scripts/pre-tool-check.py"
          }
        ]
      }
    ]
  }
}
```

Create `scripts/pre-tool-check.py`:

```python
#!/usr/bin/env python3
import json
import re
import sys


def deny(reason):
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }))


try:
    event = json.load(sys.stdin)
except (json.JSONDecodeError, UnicodeDecodeError):
    deny("Hook could not read its JSON input")
    sys.exit(0)

if event.get("tool_name") != "Bash":
    sys.exit(0)

command = event.get("tool_input", {}).get("command")
if not isinstance(command, str):
    deny("Hook could not read the Bash command")
    sys.exit(0)

patterns = [
    re.compile(r"\brm\s+-(?=[a-z]*r)(?=[a-z]*f)[a-z]+\b", re.IGNORECASE),
    re.compile(r"\bgit\s+push\b(?=[^\n]*--force(?:-with-lease)?\b)(?=[^\n]*\b(?:main|master)\b)", re.IGNORECASE),
    re.compile(r"\b(?:drop\s+database|truncate\s+table)\b", re.IGNORECASE),
]

if any(pattern.search(command) for pattern in patterns):
    deny("Destructive command blocked by local hook")

sys.exit(0)
```

The hook fails closed on malformed JSON or a missing Bash command and otherwise returns no decision for safe commands. It was tested with sample PreToolUse events for a safe command, recursive deletion, force push to `main` in both argument orders, destructive SQL, malformed input, and a missing Bash command; all seven test cases exited 0 as expected and the risky cases emitted a deny decision. It has not been run inside Claude Code, and regex hooks are not a sandbox.

## Decision semantics and limitations

The official documentation distinguishes structured JSON decisions from exit-code blocking: a `PreToolUse` hook can return `hookSpecificOutput.permissionDecision: "deny"` with exit 0, or exit 2 with a blocking error. The script above uses the JSON form and exits 0 after emitting the decision; malformed input is denied explicitly rather than silently ignored. Hooks still do not make regex matching a sandbox, so combine them with OS permissions and human review.

## References

- [DEV.to: five Claude Code hooks](https://dev.to/shah_m/5-claude-code-hooks-that-stop-ai-from-running-destructive-commands-free-config-2833)
- [Official Claude Code hooks guide](https://code.claude.com/docs/en/hooks-guide)
- [Official Claude Code hooks reference](https://code.claude.com/docs/en/hooks)

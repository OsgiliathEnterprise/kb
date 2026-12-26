---
title: Make Claude Code verify its work with goals and Stop hooks
diataxis: How-to Guide
domain: developer-tools-practices
topic: ai-coding-agents
source: DEV.to Tech News
source_url: https://dev.to/ravikumar1002/claude-says-its-done-but-it-isnt-how-to-make-it-check-its-own-work-213f
date: '2026-12-26'
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- how-to
---
# Make Claude Code verify its work with goals and Stop hooks

A coding agent can say that a task is complete without having run a meaningful check. Give it a command with a clear pass/fail result, then choose how strictly that result is enforced.

## Choose the enforcement level

| Approach | What decides completion? | Best use |
| --- | --- | --- |
| A prompt instruction | The agent itself | A quick, flexible check |
| `/goal` | A separate model evaluator reading the conversation | A session-scoped condition with a measurable end state |
| A `Stop` hook | Your command, prompt, or agent hook | A rule that must run before the agent can finish |

Put the exact test, typecheck, lint, or build command in `CLAUDE.md` so the agent does not have to discover it for every task.

## Use `/goal` for a session-scoped condition

```text
/goal all tests in test/auth pass and lint is clean or stop after 20 turns
```

A useful condition includes a measurable result, the evidence the agent should show, constraints on what must not change, and a turn limit. The evaluator does **not** run commands or read files independently; it judges what the agent has already surfaced in the conversation. Ask for the command and its output, not just the claim that tests pass.

## Enforce a deterministic check with a Stop hook

Add a command hook to `.claude/settings.json`:

```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "pnpm tsc --noEmit 1>&2 || exit 2"
          }
        ]
      }
    ]
  }
}
```

Exit code `2` blocks the stop and sends the command's stderr back to the agent. Test the hook by introducing a deliberate type error and asking the agent to make a change. The agent should receive the compiler error and continue until the check passes.

![Diagram 1 — howto-claude-code-stop-hooks-and-goals](howto-claude-code-stop-hooks-and-goals-excalidraw-1.svg)

## Caveats to handle in the hook

- `Stop` does not run after a user interrupt; use the `Interrupt` event for that case. API errors fire `StopFailure` instead.
- Claude Code overrides a Stop hook after eight consecutive blocks with no tool call in between. A legitimate longer loop can raise `CLAUDE_CODE_STOP_HOOK_BLOCK_CAP`; setting it to `0` disables the cap but removes that loop safeguard.
- Hook input includes `stop_hook_active`. A script that cannot make progress should check this field and exit `0` rather than looping forever.
- Structured output can end a turn even when a Stop hook would otherwise block it. Do not treat a hook as an absolute security boundary.
- `/verify` can build and run an app for visual or runtime checks, and `/code-review` can review the diff in a fresh subagent. Tests and typechecks alone do not prove that the UI or requirements are correct.

The settings JSON was parsed successfully during this research. The agent itself was not executed; the behavior above was cross-checked against the official Claude Code documentation.

## References

- [DEV.to: Claude says it's done but it isn't — original RSS article](https://dev.to/ravikumar1002/claude-says-its-done-but-it-isnt-how-to-make-it-check-its-own-work-213f)
- [Claude Code hooks guide](https://code.claude.com/docs/en/hooks-guide)
- [Claude Code hooks reference](https://code.claude.com/docs/en/hooks)
- [Claude Code `/goal` documentation](https://code.claude.com/docs/en/goal)
- [Claude Code best practices: give the agent a check to run](https://code.claude.com/docs/en/best-practices)
- [Claude Code environment variables](https://code.claude.com/docs/en/env-vars)

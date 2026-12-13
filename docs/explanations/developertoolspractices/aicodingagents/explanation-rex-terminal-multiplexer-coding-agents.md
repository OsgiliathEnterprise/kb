---
title: 'Rex: A Terminal Multiplexer That Keeps AI Coding Agents Running After You
  Disconnect'
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: TheNewStack
source_url: https://thenewstack.io/rex-terminal-coding-agents/
date: 2026-12-05
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# Rex: A Terminal Multiplexer That Keeps AI Coding Agents Running After You Disconnect

Superlogical — the company co-founded by Mitchell Hashimoto (HashiCorp co-founder, Ghostty creator) — opened **Rex** to the public on 3 Dec 2026 after two months of beta and ~140,000 early-access signups. Rex is a free, self-hostable terminal that solves a specific problem of agentic development: coding agents are long-running processes, and developers routinely run several at once across machines. Closing a laptop or switching to an iPhone must not kill the work in flight.

## Architecture: frontend / multiplexer server split

Rex combines a **native frontend built on libghostty** with a **multiplexer backend (the Rex Server)** that executes programs and maintains session history. The separation is the core design decision:

- Closing a client application does **not** terminate the processes running on the server. Developers can reconnect from another device (including an iPhone) and attach to the same running sessions — tmux-like semantics, but with a native UI instead of a text-mode grid.
- Hashimoto's framing: *"The Rex Server has no concept of a terminal"* — the server holds *programs and panes*, not terminals, which he expects to let Rex host non-terminal applications in future ("Rex screenshots with zero terminals" within 12 months).

Platform support at launch: native clients for Apple devices; Windows client expected early 2027; Linux client planned. Servers run on Linux, Windows, and FreeBSD.

## Programmatic access for agents

Unlike tmux (which scripts can drive only through send-keys/capture-pane plumbing), Rex gives coding agents a first-class CLI and server API:

```bash
# Run a test suite in a new pane below the current one, labeled "tests"
rex run --label tests --split=below -- make test
# Block until that pane's process exits; propagate its exit code
rex wait tests; echo $?
# Grab the pane's output buffer and extract failures
rex capture -b tests | grep -- '--- FAIL'
```

An **agent skill** (a Markdown instruction file, in the same family as Claude Code skills) compatible with **Claude Code, Codex, OpenCode, and Pi** teaches agents how to use these commands. The demonstrated pattern: a primary agent launches a test suite in a separate pane, waits on it, and parses failures from the captured output without polluting its own workflow — and can extend to coordinating *other* agents in other panes (orchestration logic is still DIY).

**Lua scripts** let you react to process exits or program status changes *event-driven*, instead of polling sessions in a loop.

## Program Status Protocol (OSC 7501)

The **Activity Mode** feature rests on an open specification: the **Program Status Protocol**, carried over the new terminal escape sequence **OSC 7501**. The idea: *the program that knows its state reports it*, and the terminal keeps a current picture of every program running in it. Typical states are `idle`, `working`, `blocked`, `done`, `failed` — exactly the vocabulary a developer (or an orchestrating agent) needs when six agents are running and only one needs attention.

Key properties:

- It is **harness-independent**: any program can emit OSC 7501, so status monitoring works regardless of which coding agent or tool spawned it.
- Hashimoto wrote the spec; implementations exist in **libghostty** (and Rex has a parallel implementation). The open-source terminal runtime **Herdr Core** also implements it, making it a shared protocol rather than a Rex feature.

## Surviving a server restart: Program Resume Protocol

Client disconnect is handled for free by the client/server split; *server* restarts are harder, because processes die with the machine. The **Program Resume Protocol** addresses this: applications report the command needed to reconstruct their sessions after a restart, subject to configurable **trust rules** that determine which programs may auto-restart, in which directories they may run, and which command-line arguments are retained.

Practical caveats worth knowing before adopting it:

- Rex ships a hook that restores **Claude Code** sessions after a server restart; manually exported environment variables are *not* preserved.
- **Codex and OpenCode do not yet report** the information required for automatic restoration. Without a matching detection rule, Rex restores only the shell and its working directory.
- Resume commands and their retained arguments are stored in **plain text** with restricted file access on supported Unix systems; encryption is planned where key storage is available.

## Security trade-offs

Giving agents programmatic access to *other* terminal sessions is a real privilege expansion, and Rex's current posture is honest about its gaps:

- No usage analytics or terminal-content collection, no account required, fully self-hostable — but the application itself is **not open source**.
- Authentication currently relies on the connection mechanism itself; a dedicated authN/authZ system is planned. The documented recommendation for remote use is to tunnel over **SSH**, reusing existing credentials and avoiding an extra network listener.
- The trust rules above are the main control knob: they constrain which programs can be auto-resumed and with what arguments — important because a resume command executed automatically is effectively code execution granted by configuration.

## Why it matters for agent workflows

Rex sits in the same design space as tmux (session persistence), but targets a different center of gravity: instead of making terminals scriptable, it makes *program state* legible to both humans and agents (OSC 7501) and gives agents a stable API surface (run/wait/capture + skills). For anyone running multiple coding agents in parallel, the two properties that don't exist in tmux are: (1) structured status you can monitor without parsing screen text, and (2) a documented session-reconstruction story for server restarts.

![Rex architecture](./explanation-rex-terminal-multiplexer-coding-agents.svg)

## References

- [Ghostty's creator built a terminal that keeps AI coding agents running after you disconnect (The New Stack, Amanda Caswell, 4 Dec 2026)](https://thenewstack.io/rex-terminal-coding-agents/)
- [A Terminal Protocol for Program Status (OSC 7501) — Mitchell Hashimoto](https://mitchellh.com/writing/program-status-osc7501)
- [Program Status Protocol · Rex Docs](https://www.superlogical.com/rex/docs/build/program-status)
- [Program Resume Protocol · Rex Docs](https://www.superlogical.com/rex/docs/build/program-resume)
- [Rex agent skill documentation](https://www.superlogical.com/rex/docs/automate/agent-skill)
- [Rex remote access documentation (SSH recommendation)](https://www.superlogical.com/rex/docs/linux/remote-access)

---
title: 'VS Code 1.148: Agent Hosts Get Keep-Awake, Dev Containers, and Per-Host Sandbox
  Profiles'
diataxis: Explanation
domain: developer-tools-practices
topic: ai-coding-agents
source: Developpez
source_url: https://visualstudio.developpez.com/actu/389696/Microsoft-publie-Visual-Studio-Code-1-148-qui-permet-d-empecher-la-mise-en-veille-de-votre-PC-lorsque-les-agents-IA-sont-actifs-et-de-creer-des-conteneurs-de-developpement-pour-les-sessions-d-agent/
date: 2026-12-02
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- explanations
---
# VS Code 1.148: Agent Hosts Get Keep-Awake, Dev Containers, and Per-Host Sandbox Profiles

Microsoft released Visual Studio Code **1.148** (December 2026) as a release almost entirely focused on making the editor work *for* AI agents rather than just hosting them. The headline changes: a preview setting that keeps the machine awake while an agent works, experimental dev containers created on demand for agent sessions, reusable sandbox profiles per remote agent host, and a worktree cleanup tool to reclaim disk from abandoned agent worktrees.

## Why this release matters

Long-running agent runs keep colliding with OS power management: the laptop sleeps mid-task, the SSH session dies, and the run is lost. 1.148 treats "an agent is working" as a first-class system state instead of an accident to be worked around. The same logic extends to isolation (dev containers) and policy (sandbox profiles): each feature removes one reason to hand-roll your own agent-runner infrastructure.

## Keep-awake while agents work (Preview)

A supported agent host can now hold the machine awake during active turns and release the resource shortly after the task ends. The new setting is:

```jsonc
// .vscode/settings.json
{
  "sessions.keepAwakeWhileWorking": "whenPluggedIn" // default
}
```

Three modes:

| Value | Behavior |
| --- | --- |
| `whenPluggedIn` (default) | Prevents idle sleep only while on AC power |
| `always` | Prevents idle sleep during agent runs, including on battery |
| `never` | Allows idle sleep even while the agent is running |

Notably this holds **even after the editor window is closed** — the agent host process keeps the machine active on its own. The flip side: if you want an unattended overnight run, `always` on battery will drain the laptop; plan accordingly.

## Dev containers for agent sessions (Experimental)

Agents can now run in an isolated Linux container **without anyone writing a dev container configuration first**. These are Ubuntu containers that contain an agent host and store their files in a Docker volume. They can be created:

- on the local machine, or
- on a connected SSH host, WSL distribution, or dev tunnel that has Docker.

Manual creation path: **Remote Environments** → pick the connected host → *More actions* menu → **Create a Dev Container**. On a local machine, group the environment list by type (*Filter → Group by → Type*) and use the entry in the "Dev Containers" group. Then select that dev container in the environment selector to start the session inside it.

The more interesting part is agent-initiated handoff. With:

```jsonc
{
  "chat.agentHost.devContainer.handoff.enabled": true
}
```

an agent can create a dev container **from an existing session** — for example when you ask it to do something in an isolated environment. It creates the container on the host where the session is running, continues the task in a new session inside the container, and can report back to your original session when the operation finishes. That closes a common loop: "do this risky thing without touching my working tree" no longer requires pre-provisioned infrastructure.

## Sandbox profiles for remote environments (Experimental)

When using remote agent hosts, you may want different sandbox rules per host — e.g., let a build server reach the network freely while restricting a shared machine. Sandbox profiles let you save a named set of agent sandbox settings and assign one to each remote agent host, so policy follows the machine rather than being re-typed per session.

## Worktree cleanup tool

Remote hosts accumulate inactive agent worktrees that quietly eat disk space. 1.148 adds a cleanup utility that reclaims space from those inactive worktrees on remote hosts — the first time VS Code ships dedicated garbage collection for agent artifacts.

## Other changes in this release

- **Chat performance**: Agent Host chat replies render ~30% faster on average than the previous stable version (less waiting before a response starts).
- **Credential prompts**: sudo, SSH, and git password prompts are surfaced to the user without exposing the secrets to the model — a meaningful trust boundary for agents with shell access.

## Practical takeaways

1. For unattended local runs, set `sessions.keepAwakeWhileWorking` to `always` on battery (accept the drain) or keep it on AC power with the default.
2. Enable `chat.agentHost.devContainer.handoff.enabled` if you want agents to self-isolate risky operations; treat dev containers as disposable — files live in a Docker volume, not your repo.
3. On shared/remote hosts, define sandbox profiles per host before giving an agent broad shell access: the default posture should be least-privilege, with the build server getting network egress explicitly.
4. Run the worktree cleanup tool periodically on any remote host that has hosted many agent sessions — inactive worktrees are invisible disk leaks otherwise.

## Diagram

![VS Code 1.148 Agent Session Lifecycle](diagram-vscode-1-148-agent-session-lifecycle.svg)

## References

- [Developpez: Microsoft publie VS Code 1.148 (source article)](https://visualstudio.developpez.com/actu/389696/Microsoft-publie-Visual-Studio-Code-1-148-qui-permet-d-empecher-la-mise-en-veille-de-votre-PC-lorsque-les-agents-IA-sont-actifs-et-de-creer-des-conteneurs-de-developpement-pour-les-sessions-d-agent/)
- [Microsoft official release notes: VS Code 1.148](https://code.visualstudio.com/updates/v1_148/)

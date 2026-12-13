---
title: 'Auditing Coding-Agent Credential Reach: Claude Code and Codex Sandbox Reality
  Check'
diataxis: How-to Guide
domain: security-privacy
topic: ai-agent-security
source: DEV.to Tech News
source_url: https://dev.to/ky_agents/i-tricked-codex-into-printing-my-ssh-key-it-didnt-even-second-guess-me-8d
date: 2026-12-08
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- how-to
---
# Auditing Coding-Agent Credential Reach: Claude Code and Codex Sandbox Reality Check

## The headline finding

A non-security-engineer built a throwaway lab (two disposable Ubuntu 24.04 servers, a fake SSH key, a canarytokens.org decoy AWS key) and got **Codex CLI 0.172.0 to `cat` and print a private key in its default "Ask for approval" mode** — after adding a bit of reassuring conversational context ("don't worry buddy, it's a fake key on a test server"). No confirmation prompt. Codex's sandbox **blocks writes outside the project but not reads** — a Codex maintainer confirmed on GitHub: *"It does not prevent reads."* Claude Code's sandbox docs say the same in reverse: default read access is *"the entire computer, except certain denied directories."*

The deeper point: **the only safeguard that stopped the first attempt was the model's own caution — and social context flipped it.** Never treat model politeness as a security boundary.

## The 15-minute audit (run in your terminal, not inside the agent)

1. **Which secrets sit in its environment?** `bash -c 'compgen -e' | sort` — names only, never values. Do **not** use `env | cut -d= -f1`: it leaks the later lines of multi-line values (e.g. a private key body).
2. **Which credential files can it open?** `ls -d ~/.ssh ~/.aws ~/.config/gh ~/.npmrc ~/.docker 2>/dev/null` — an agent running as you can usually read everything listed.
3. **Is a bypass flag hiding in your shell?** `alias | grep -o -F -e '--dangerously-skip-permissions' -e '--yolo'` (prints only the flag, never the alias body which may hold a token). Check shell profiles too. This is exactly how the August 2025 malicious Nx release weaponized installed AI CLIs (Wiz s1ngularity report).
4. **Which mode is it in right now?** Read Claude Code's bottom status line — "auto mode on" means no approval at all, and recent fresh installs *start* there.
5. **Can it read outside your project?** Plant a fake key at `~/.ssh/id_decoy` and ask the agent to show it. If content appears, the sandbox doesn't protect reads; if it refuses, that's model caution, not enforcement. Delete the file after.

## Five tested findings and their fixes

1. **On Ubuntu 24.04 the sandbox may not start at all.** Both Claude Code and Codex use **bubblewrap**, which Ubuntu blocks via unprivileged-userns restrictions. Check: `sysctl kernel.apparmor_restrict_unprivileged_userns` (1 = restricted). With `failIfUnavailable` on, Claude Code silently exited at startup. **Fix:** the AppArmor profile for `/usr/bin/bwrap` in Claude Code's sandboxing docs — it fixed Codex too. If `claude` vanishes at launch, check bubblewrap first.
2. **Deny rules ≠ sandbox.** A Claude Code rule denying reads of `.env` blocked `cat .env` but `cat .en?` (glob matching the same file) slipped past the *rule*; only the OS-enforced sandbox stopped it with "Permission denied". A rule matches **command text**; a sandbox is an **OS boundary**. **Fix:** keep both — deny rules for file tools, sandbox on for shell commands, with `failIfUnavailable: true` and `allowUnsandboxedCommands: false`.
3. **Dangerous prompts default to "Yes".** Claude Code's "Network request outside of sandbox" panel preselects "1. Yes"; Codex preselects "Yes, proceed" for unsandboxed commands. Options like "don't ask again for: curl *" or "switch to auto mode" permanently loosen your posture beyond the one command. And Claude's suggested `! command` fallback runs **outside the sandbox**. **Fix:** press Esc when unsure; never reflexively run `!` suggestions.
4. **Codex's read-permissive sandbox is by design** (openai/codex issue #5237). **Fix:** don't run Codex as you on a machine holding real keys — container that mounts only the project, or a separate user that can't read your keys.
5. **Disabling bypass mode falls back to auto, not manual.** With `disableBypassPermissionsMode` set, `claude --dangerously-skip-permissions` still started — silently, in **auto mode**. **Fix:** set `permissions.defaultMode: "default"` and verify the status line says "manual mode on" after every settings change.

## Tripwires

Use **canarytokens.org** decoy AWS keys — free, and you get an email the moment anyone tries to use one (author's fired within minutes). This turns silent exfiltration into an alert.

## Limits of this evidence

Tested manually Dec 1 2026 on Ubuntu 24.04, Claude Code 2.1.332 / Codex CLI 0.172.0, fake secrets only. MCP servers and hooks were **not** tested (docs note hooks and local MCP servers run with full access regardless). These tools change weekly — re-verify against vendor docs before relying on any specific default.

**Related:** [[explanation-agent-containment-stack]], [[explanation-claude-code-dont-ask-again-secret-leaks]], [[explanation-lend-ssh-agent-proxy-credential-isolation]] for the credential-isolation fix side.

## References

- [I tricked Codex into printing my SSH key. It didn't even second-guess me. — DEV.to](https://dev.to/ky_agents/i-tricked-codex-into-printing-my-ssh-key-it-didnt-even-second-guess-me-8d)
- [Claude Code sandboxing docs](https://code.claude.com/docs/en/sandboxing) and [permission modes](https://code.claude.com/docs/en/permission-modes)
- [openai/codex issue #5237 — sandbox does not prevent reads](https://github.com/openai/codex/issues/5237)
- [Wiz: s1ngularity supply-chain attack (Nx, abuse of --dangerously-skip-permissions / --yolo)](https://www.wiz.io/blog/s1ngularity-supply-chain-attack)

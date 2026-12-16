---
title: 'Netflix''s Agent Isolation Wrapper: bubblewrap/seatbelt Sandboxing with an
  MITM Proxy and Platform-Owned Policy'
diataxis: Explanation
domain: ai-infrastructure
topic: agent-infrastructure
source: Netflix TechBlog
source_url: https://netflixtechblog.com/isolating-observing-and-controlling-ai-agents-c8f6e4c505e7
date: 2026-12-16
keywords:
- knowledge-base
- agent-infrastructure
- ai-infrastructure
- explanations
---
# Netflix's Agent Isolation Wrapper: bubblewrap/seatbelt Sandboxing with an MITM Proxy and Platform-Owned Policy

Netflix lets developers choose their own agentic harnesses and models (no corporate mandate), which makes the attack surface "effectively unbounded" — per-harness security integration would never scale. When an agent acts on a developer's behalf it inherits the developer's trusted identity *without the developer's judgment*. Netflix's answer is an isolation wrapper that guarantees three properties **in whatever runtime agents already run in** (laptops, VMs, pods), rather than forcing migration to a special agent platform. See diagram: [netflix-agent-sandbox-wrapper.excalidraw](netflix-agent-sandbox-wrapper.svg)

## The three security properties

An agent is considered secure when:

1. **Unique identity** → narrowly scoped authorization rules (what the agent can/cannot do).
2. **Fleetwide observability** → what it connected to, what it asked for, whether policy allowed it.
3. **Fleetwide enforceability** → critical policies (e.g. "no agent may do harmful action X") apply everywhere at once.

Migrating everything onto a purpose-built agentic runtime platform would guarantee these but is impractical — slow migration leaves agents exposed in the meantime. Instead Netflix enforces the properties where agents already run.

## Architecture: isolation wrapper + two outside processes

Inspired by the [Anthropic Claude Sandbox](https://github.com/anthropics/sandbox-runtime), every agent launches inside a wrapper that invokes **bubblewrap** (Linux: fresh isolated network/filesystem/procfs namespaces) or a restricted **seatbelt** profile (macOS). Two processes deliberately run *outside* the sandbox:

- **MITM proxy** — controls L4/L7, TLS and DNS traffic; enforces network-level access policy; attaches the agent's unique identity to outbound requests (the sandboxed agent holds **no valid credentials**). Netflix notes few external sandbox products broker **mTLS certificates**, which was a hard requirement to keep credentials out of the sandbox.
- **Management server** — coordinates the isolated environment and proxy, and propagates new policies.

Policies are a **custom protobuf schema** (expressible as yaml/json), pushed from a central control plane per agent — granular down to a single HTTP method, path, or GraphQL mutation, up to terminating the agent. Infrastructure activity streams to a central collector for fleetwide introspection.

### Why OS-native isolation as the default tier

Defaulting everyone to a VM gives stronger guarantees but breaks the "meet agents where they are" goal: engineers debug launchd/systemd configs that need host visibility, build with bespoke laptop toolchains, and develop iOS/macOS apps that can't cross-compile from a Linux container. So the default tier is OS-native isolation *paired with detection and monitoring*, with full VM isolation available as a stronger tier for higher-risk scenarios. No single mechanism is trusted alone — it is one control among several.

## Rollout mechanics

- Netflix identified all major agentic **entry points** and worked with owners to inject sandbox startup into the harness launch sequence (e.g. the internal Claude Code wrapper script now starts the sandbox before exec'ing the real binary). Because the technology is workload-agnostic, coverage came quickly.
- **Productivity valve**: workflows incompatible with the default layer (e.g. an agent troubleshooting over SSH, but the sandbox denies SSH keys by default) get an **opt-out with a required reason**. Netflix kept majority coverage and turned opt-out reasons into a prioritized backlog of knobs and use-case-specific concessions.

## The policy-management failures (the valuable part)

Two intuitive designs failed at scale:

1. **Deny-by-default network policy owned by workload teams**, bootstrapped by a "learn mode" (observe agent behavior for days/weeks, auto-derive a baseline; exceptions approved via UI/Slack/CLI). Result: *the worst of both worlds* — owners were interrupted constantly by approval requests they didn't understand, and security did **not** improve because the effective policy became an ever-expanding allowlist of reflexive "approve" clicks. Learn mode didn't fix it.
2. **"Zones" — command-level escalation** instead of raw network rules. Named policy boundaries (e.g. `networkless`, `full_network`) that a command can escalate into: policy says `/usr/bin/git may run in the full_network zone`, and the agent runs `sandbox escalate --zone=<zone> <command>` — effectively "sudo for sandbox policies". In practice owners found command-level policies as ambiguous as network-level ones, and agents used the escalation mechanism inconsistently, dumping the confusion on their human owners. Mostly abandoned at scale.

**What works instead: platform-owned policy.** Agent activity is collected centrally; when real risk emerges, the platform enforces a policy quickly and everywhere without waiting on per-team owners. Controls are derived from real usage, so only useful controls get rolled out. Owners stay productive; security no longer depends on owners authoring policy.

## Alternatives considered and rejected

- **Harness-native sandboxes** (Claude Code, Codex built-ins): harness-specific (they need harness-agnostic coverage of coding *and* non-coding agents), no integration with Netflix authn/authz, no centralized observability or policy management.
- **OSS agentic runtime frameworks** (e.g. NVIDIA OpenShell and similar, which implement a very similar architecture): rejected on timing — immature when the project started, and the bulk of work was Netflix-specific integration (like mTLS brokering). Migration remains possible; ROI not yet justified.

Next steps at Netflix: stricter isolation tiers (VMs), closing workload-compatibility gaps, and frictionless platform-derived policy.

## Related in this KB

- [[explanation-gvisor-cncf-donation-agent-sandbox]] — the container-level alternative (gVisor) for agent workloads
- [[explanation-reference-picovms-deterministic-agent-environments]] — deterministic VM environments for agents
- [[how-to-sara-separating-action-induction-from-runtime-authorization]] — runtime authorization for tool-using agents
- [[explanation-sandweaver-workload-aware-rlvr-sandbox]] — workload-aware sandboxing for coding-agent post-training

## References

- Netflix TechBlog: [Isolating, observing and controlling AI agents](https://netflixtechblog.com/isolating-observing-and-controlling-ai-agents-c8f6e4c505e7)
- Anthropic sandbox-runtime (design inspiration): [anthropics/sandbox-runtime on GitHub](https://github.com/anthropics/sandbox-runtime)
- bubblewrap (Linux user-namespace sandbox): [containers/bubblewrap on GitHub](https://github.com/containers/bubblewrap)
- OpenShell OSS agentic runtime: [NVIDIA/OpenShell on GitHub](https://github.com/NVIDIA/OpenShell)
- Comparable community designs with bubblewrap/seatbelt + TLS-terminating proxy: [moolen/bbox](https://github.com/moolen/bbox), [agent-creance design doc](https://github.com/tobyS/agent-creance/blob/main/docs/design.md)

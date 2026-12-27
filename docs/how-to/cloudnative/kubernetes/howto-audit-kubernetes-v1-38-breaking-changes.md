---
title: Audit Kubernetes v1.38 breaking changes before upgrading
diataxis: How-to Guide
domain: cloud-native
topic: kubernetes
source: DEV.to Tech News
source_url: https://dev.to/mango7777/kubernetes-v138-sneak-peek-4-breaking-changes-before-the-december-16-release-42jo
date: '2026-12-26'
keywords:
- knowledge-base
- kubernetes
- cloud-native
- how-to
---
# Audit Kubernetes v1.38 breaking changes before upgrading

The DEV.to article summarizes four changes from Kubernetes v1.38. The official November 23 sneak peek confirms the underlying KEPs, but the article's title refers to a pre-release state; verify behavior against the final v1.38 release notes before scheduling an upgrade.

## Upgrade audit checklist

1. **Remove removed kubectl environment variables.** `KUBECTL_REMOTE_COMMAND_WEBSOCKETS` and `KUBECTL_PORT_FORWARD_WEBSOCKETS` are removed. WebSockets became the default for remote command and port-forward in v1.30/v1.31, with SPDY fallback; old scripts that only set these variables should be cleaned up.
2. **Migrate kuberc allowlist syntax.** The stable v1 API drops the `name` key. Existing `allowlist` entries must use `command` instead, as described in KEP-3104.
3. **Change the cgroup driver configuration.** v1.38 rejects the legacy `cgroupDriver` field unless `LegacyCgroupDriverFallback` is enabled. The container runtime must report its cgroup driver through `RuntimeConfig` and start before kubelet. kubeadm no longer defaults to `systemd`, and its preflight check fails if the selected driver is unsupported (KEP-4033).
4. **Review pod-level swap behavior.** With `LimitedSwap` and pod-level resources, if a Pod's memory request equals its limit, no swap is allowed for the Pod or its containers even when an individual container request is lower (KEP-2837).
5. **Plan the cgroup v1 retirement.** v1.38 still emits a warning when running on cgroup v1. The `failCgroupV1` setting defaults to true, which would make the kubelet fail at startup; `failCgroupV1: false` is only a temporary compatibility option while moving to cgroup v2 (KEP-5573).

For each cluster, inspect kubelet, kubeadm, kuberc, and runtime configuration against these items in a staging upgrade before production.

## References

- [DEV.to: four Kubernetes v1.38 breaking changes](https://dev.to/mango7777/kubernetes-v138-sneak-peek-4-breaking-changes-before-the-december-16-release-42jo)
- [Kubernetes: official v1.38 sneak peek](https://kubernetes.io/blog/2026/11/23/kubernetes-v1-38-sneak-peek/)
- [Existing Kubernetes v1.38 PID-limit note](howto-kubernetes-v1-38-per-pod-pid-limits.md)

---
title: Report Kubernetes v1.38 node drain progress with kubectl
diataxis: How-to Guide
domain: cloud-native
topic: kubernetes
source: kubernetes io
source_url: https://kubernetes.io/blog/2026/12/31/kubernetes-v1-38-kubectl-drain-node-conditions/
date: 2027-01-01
keywords:
- knowledge-base
- kubernetes
- cloud-native
- how-to
---
# Report Kubernetes v1.38 node drain progress with kubectl

Kubernetes v1.38 adds an alpha node-lifecycle capability that lets `kubectl drain` publish two Node conditions: `DrainInProgress` and `Drained`. This gives maintenance controllers and dashboards a shared signal instead of inferring drain state from cordoning, Pod eviction, and command output.

The capability is disabled by default and requires `kubectl` v1.38 or later.

![Node drain condition state transitions](kubernetes-node-drain-conditions.svg)

## Enable reporting during drain

```shell
KUBECTL_DRAIN_NODE_CONDITIONS=true kubectl drain <node-name>
```

The environment variable enables condition reporting for this invocation; it is not a permanent cluster-wide setting.

## Inspect the published conditions

```shell
kubectl get node <node-name> \
  -o jsonpath='{range .status.conditions[?(@.type=="DrainInProgress" || @.type=="Drained")]}{.type}={.status} reason={.reason}{"\n"}{end}'
```

A successful drain can produce:

```text
DrainInProgress=False reason=KubectlDrainCompleted
Drained=True reason=KubectlDrainCompleted
```

| Event | `DrainInProgress` | `Drained` | Reason |
|---|---|---|---|
| Drain starts | `True` | `False` | `KubectlDrainStarted` |
| Selected criteria are met | `False` | `True` | `KubectlDrainCompleted` |
| Drain fails or times out | `False` | `False` | `KubectlDrainFailed` |
| `kubectl uncordon` clears observations | `False` | `False` | `KubectlUncordoned` |

`Drained=True` has a narrow meaning: the criteria selected by that particular `kubectl drain` invocation were met. It does not prove that the Node has no Pods, that another drain implementation would select the same Pods, or that the Node is ready for termination.

## Return the Node to service

Use the same capability when uncordoning so the observations are cleared:

```shell
KUBECTL_DRAIN_NODE_CONDITIONS=true kubectl uncordon <node-name>
```

## Operational caveats

- Publishing conditions patches the Node `status` subresource. The caller needs `patch` permission on `nodes/status`, separate from permission to update the Node object while cordoning.
- Reporting is best effort. A failed status update produces a warning without changing the original drain result.
- A process or host failure can leave stale `DrainInProgress=True` state. Inspect condition timestamps and clear stale state with an authorized administrator action.
- Programs using the kubectl drain library do not publish these conditions automatically; they must configure the drain helper's `ConditionReporter`.

## References

- [Kubernetes: Reporting Node Drain Progress](https://kubernetes.io/blog/2026/12/31/kubernetes-v1-38-kubectl-drain-node-conditions/) — original RSS article
- [Kubernetes Node lifecycle conditions reference](https://kubernetes.io/docs/reference/node/node-lifecycle-conditions/)
- [KEP-5683: Node Lifecycle Conditions](https://www.kubernetes.dev/resources/keps/5683/)

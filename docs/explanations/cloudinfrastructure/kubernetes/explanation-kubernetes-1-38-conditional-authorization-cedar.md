---
title: 'Kubernetes 1.38 Conditional Authorization (KEP-5681): Content-Aware RBAC with
  Cedar, Explained'
diataxis: Explanation
domain: cloud-infrastructure
topic: kubernetes
source: TheNewStack
source_url: https://thenewstack.io/kubernetes-conditional-authorization-cedar/
date: 2026-12-16
keywords:
- knowledge-base
- kubernetes
- cloud-infrastructure
- explanations
---
# Kubernetes 1.38 Conditional Authorization (KEP-5681): Content-Aware RBAC with Cedar, Explained

A Kubernetes role can let a deployment bot update an application — useful right up until someone asks the more specific question: *can the bot update the Deployment only if the change leaves privileged containers out of it?* The verb is still `update`. RBAC sees verbs, apiGroups, resources, and namespaces — **not what is in the request body**. Kubernetes 1.38 (released 2026-12-16) introduces **conditional authorization** as an alpha feature (KEP-5681, feature gate `ConditionalAuthorization`, default off) to close that gap.

[explanation-kubernetes-1-38-conditional-authorization-cedar.excalidraw](explanation-kubernetes-1-38-conditional-authorization-cedar.svg) — the two-phase flow: authorization returns a ConditionSet, validating admission enforces it against the final object.

## The two-phase model: check what you know, then check the object

Authorizers run early in the request chain and deliberately never see the request body. The KEP splits the decision instead:

1. **Authorization phase** — the authorizer sees only metadata (who, verb, resource, namespace) and returns `Allow`, `Deny`, `NoOpinion`, or the new **`Conditional`** decision carrying a **`ConditionSet`**: residual expressions over the data that is still unknown.
2. **Validating admission phase** — a built-in, always-on **`AuthorizationConditionsEnforcer`** plugin (ordered *before* other validating webhooks) evaluates the conditions against the old/new objects — *after* admission plugins have had a chance to mutate them — and enforces the concrete result.

Two properties make this safe:

- **Partial evaluation** prunes everything that metadata alone already decides. A request that can *never* become authorized regardless of object contents is rejected at the authorization stage (no object decode → no DoS amplification). Pruning is deterministic, so cached decisions stay sound.
- **Atomicity**: condition evaluation has no access to the policy store, so the two-phase result equals what a single-phase authorizer with direct object access would have returned — the same decision, whether the policy was expressed as `spec.storageClassName == "dev"` or as opaque `policy16`.

Supporting API changes: `SubjectAccessReview`/`SelfSubjectAccessReview` gain condition support (so `kubectl auth can-i` shows users which conditions bind them), a new **`AuthorizationConditionsReview`** API lets out-of-tree/webhook authorizers evaluate their opaque conditions, and apiserver ships a **CEL condition evaluator** in-process. Conditions carry `Allow`/`Deny`/`NoOpinion` effects; initial coverage is `create`, `update`, `patch`, `delete`, `deletecollection`, and connect requests. A subtlety worth knowing: because residual errors short-circuit, `&&`/`||` are **not commutative** during partial evaluation.

## Why AI agents made this urgent

Lucas Käldström (AWS open-source Cedar team, the KEP author), interviewed at KubeCon NA, started on this before agents made fine-grained permissions a hot topic — but agents accelerated it. Teams now grant powerful software permission to act *on someone's behalf*, and verb-level RBAC cannot express "you may write, but not *that*".

Pairing RBAC with separate validating admission policies works, but engineers have to reconstruct what is allowed from **rules expressed in different places**. Conditional authorization unifies the expression: the permission for a deployment bot is written once, in terms of the change you're willing to admit — and Kubernetes guarantees enforcement without depending on any other admission plugin existing.

Käldström built a proof of concept in **Cedar**: [`upbound/kubernetes-cedar-authorizer`](https://github.com/upbound/kubernetes-cedar-authorizer). It starts from what Kubernetes already knows (principal, action, namespace), resolves everything partial evaluation allows, and defers object-dependent checks to validation. "We keep going and try to do as much as we can."

## Finding the permission nobody meant to grant

Cedar's **automated reasoning** tools turn policy review from reading into querying. Example: an agent that can *read internal data* and separately *write to an external destination* looks fine reviewed permission-by-permission; together they are a data-exfiltration path. A mathematical solver searches for combinations where permissions compose into unintended capability and returns a concrete witness case to examine — "I won't think of every possible case when it gets complicated, right?"

Two harder layers:

- **Multi-hop delegation (MCP)**: when an agent invokes a tool on an MCP server that uses *its own* credentials to reach GitHub, review must account for what the caller can do directly *and* what the server can do on the caller's behalf. A review that stops at the first hop misses the access the second hop adds.
- **Cedar Woodpecker** ([`luxas/cedar-woodpecker`](https://github.com/luxas/cedar-woodpecker)): a PoC that models permission paths and checks whether their composition crosses a boundary the team intended to enforce — named after the bird that finds the soft spot in the tree rather than pecking the strongest part.

The practical question to ask before granting an agent another tool: **what does adding that tool do to the permissions of the system as a whole?**

## Status and caveats

- Alpha, gated by `ConditionalAuthorization` (default `false`) in 1.38; requests that don't support conditions fail closed if an authorizer returns one.
- Aggregated API servers **must** use `kube-apiserver` as their first authorizer; other configurations are unsafe/undefined.
- Read requests are not covered initially (a separate generalized CEL selector syntax is envisioned); conditions may still be returned for any verb in SAR responses so extensions can build on them.
- The Cedar authorizer and Woodpecker are proofs of concept, not shipped products.

## See also

- `explanation-securing-kubernetes-ai-agent-workloads` in this folder — the four-control-plane containment model this slots into.
- `identity-security/authorization/howto-define-policy-as-code-rego-cedar` — hands-on Cedar policy authoring.

## References

- [The New Stack: Kubernetes 1.38 conditional authorization, explained with Cedar](https://thenewstack.io/kubernetes-conditional-authorization-cedar/)
- [KEP-5681: Conditional Authorization](https://github.com/kubernetes/enhancements/blob/master/keps/sig-auth/5681-conditional-authorization/README.md)
- [Kubernetes 1.38 release notes](https://kubernetes.io/releases/1.38/) and [release blog](https://kubernetes.io/blog/2026-12-16/kubernetes-v1-38-release/)
- [Cedar open-source project (AWS)](https://aws.amazon.com/about-aws/whats-new/2023/05/cedar-open-source-language-access-control/)
- [Proof of concept: upbound/kubernetes-cedar-authorizer](https://github.com/upbound/kubernetes-cedar-authorizer)
- [Experiment: luxas/cedar-woodpecker](https://github.com/luxas/cedar-woodpecker)

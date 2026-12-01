---
title: How to Build a Least-Privilege Sandbox for AI Agents on Kubernetes
diataxis: How-to Guide
domain: cloud-infrastructure
topic: kubernetes
source: DZone AI/ML
source_url: https://dzone.com/articles/kubernetes-ai-agent-security
date: 2026-12-01
keywords:
- knowledge-base
- kubernetes
- cloud-infrastructure
- how-to
---
# How to Build a Least-Privilege Sandbox for AI Agents on Kubernetes

## Overview
A production AI agent reads data, calls tools, and writes things at machine speed along action sequences nobody enumerated in advance. The default instinct — hand it a broad service account and move on — creates standing access with an unreviewed blast radius. This howto implements the reference pattern from DZone's hands-on lab: **agents hold identity but zero Kubernetes API permissions; all authority flows through one trusted tool broker** that verifies tokens via the TokenReview API, enforces an allowlist and a mutation budget, and is itself locked down by RBAC and NetworkPolicy. Runnable in 30–45 minutes.

## Why Agents Break Ordinary RBAC Thinking
1. **Non-deterministic action sequences** — you can write "allow exactly what it needs" for a controller because it does the same thing every time; an agent's next action depends on model output, tool results, and conversation state.
2. **Tools are the attack surface** — an agent with a dozen tools is a dozen small programs; read access to private data plus a publish-capable tool, combined by an actor that sees no reason not to, is the canonical failure shape.
3. **Identities outlive tasks** — tokens issued for a ten-minute job become standing access when the session never ends.

## Prerequisites
- A cluster with a **policy-enforcing CNI** (Calico or Cilium). kind's default CNI installs NetworkPolicy objects but never enforces them — egress tests will silently pass there. `minikube start --cni=calico` is a known-good starting point.
- `kubectl` and `kustomize` (or kubectl 1.14+).
- Cluster nodes with registry access (Python 3.12 images).

## Step 1: Namespace with Restricted Pod Security + Bare ServiceAccounts
```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: agent-lab
  labels:
    pod-security.kubernetes.io/enforce: restricted
    pod-security.kubernetes.io/enforce-version: latest
    pod-security.kubernetes.io/audit: restricted
    pod-security.kubernetes.io/audit-version: latest
    pod-security.kubernetes.io/warn: restricted
    pod-security.kubernetes.io/warn-version: latest
```
Create ServiceAccounts `agent-reader`, `agent-writer`, `tool-broker` with **no roles attached** — projected tokens, not RBAC grants, are the source of agent authority.

## Step 2: Give the Broker — and Only the Broker — Scoped API Rights
The broker needs exactly two capabilities:
1. `create` on `tokenreviews` (ClusterRole; TokenReview is cluster-scoped) to verify agent tokens.
2. `get`/`patch`/`update` on the **single named** ConfigMap `agent-output`.

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: agent-lab-tokenreview
rules:
- apiGroups: ["authentication.k8s.io"]
  resources: ["tokenreviews"]
  verbs: ["create"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: agent-lab-output-writer
  namespace: agent-lab
rules:
- apiGroups: [""]
  resources: ["configmaps"]
  resourceNames: ["agent-output"]   # least privilege is measured against the specific resource
  verbs: ["get", "patch", "update"]
```
Bind both to `tool-broker` only.

## Step 3: The Broker (TokenReview, Allowlist, Budget, Audit)
A stdlib-only Python service that implements every control:

- **Authentication**: POST the presented bearer token to `/apis/authentication.k8s.io/v1/tokenreviews` with `spec.audiences: ["agent-tools"]` using the broker's own in-cluster credentials. Check `status.authenticated` **and** that `status.audiences` contains `agent-tools` (a token valid only against the API server's own audience would otherwise pass). The broker never decodes the JWT itself — only the API server can vouch for validity, identity, and audience; re-implementing this is how confused-deputy holes are born.
- **Authorization**: reader may `GET /artifacts/internal-note`; writer may `POST /publish`. Wrong pairing → 403; missing/bad token → 401.
- **Budget**: N successful publishes per identity (lab: 3); the fourth returns 429. In-memory in the lab; use durable state in production.
- **Audit**: one JSON line per request (timestamp, request id, username, action, status). The token is never logged — the most common way identity systems leak is through their own logs.
- **Inputs**: JSON only, 100 KiB cap, non-empty length-limited fields.

## Step 4: Agent Pods — Projected Tokens, Nothing Else
```yaml
spec:
  serviceAccountName: agent-reader
  automountServiceAccountToken: false   # the whole point: no API access at all
  volumes:
  - name: agent-token
    projected:
      sources:
      - serviceAccountToken:
          audience: agent-tools
          expirationSeconds: 3600
          path: token
```
- `automountServiceAccountToken: false` means the in-cluster API credential is never mounted; `kubectl auth can-i` confirms these identities cannot touch the API.
- All containers run a restricted-compatible profile: non-root, `seccompProfile.type: RuntimeDefault`, `allowPrivilegeEscalation: false`, all capabilities dropped, read-only root filesystem.
- The caller reads the projected token **fresh from disk on every call** — projected tokens rotate, so caching them is a bug.

## Step 5: Shrink the Network Blast Radius
```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: agent-default-deny
  namespace: agent-lab
spec:
  podSelector:
    matchLabels: {agent-lab/component: agent}
  policyTypes: [Ingress, Egress]
  ingress: []   # deny all inbound to agent pods
  egress:
  - to:
    - podSelector: {matchLabels: {app: tool-broker}}
    ports: [{protocol: TCP, port: 8080}]
  - to:
    - namespaceSelector: {matchLabels: {kubernetes.io/metadata.name: kube-system}}
      podSelector: {}
    ports: [{protocol: UDP, port: 53}, {protocol: TCP, port: 53}]
```
A second policy locks the broker's ingress to agent pods on 8080. This is what turns "the agent decided to exfiltrate" into "the connection timed out."

## Step 6: Verify Like an Adversary
Run the lab's test matrix and check expected results: reader can read but not publish (403); writer can publish until budget, then 429; forged/other-audience tokens → 401; direct API calls from agent pods fail; external egress (e.g. 1.1.1.1:443) times out — **on a policy-enforcing CNI**. If the external-egress test succeeds, your CNI is not enforcing NetworkPolicy.

## Production Notes
- The lab's in-memory budget must become durable state (e.g. a counter object or rate-limit service).
- The broker becomes the most attractive target in the system — keep its RBAC the tightest and audit it hardest.
- Per-agent projected tokens mean token plumbing everywhere; accept that as the price of verified identity for non-deterministic actors instead of standing access reviewed never and rotated never.

## Relevance to Our Domain
This is a reusable reference pattern for any agentic workload on Kubernetes: **identity without API permission + single verified write path + budget + default-deny network policy**. It pairs with our [Kubernetes security](../../../explanations/cloudinfrastructure/kubernetes/explanation-securing-kubernetes-ai-agent-workloads.md) notes and the broader AI-agent-security literature; the TokenReview audience-check detail (checking `status.audiences`, not just `authenticated`) is a subtle correctness point most hand-rolled schemes miss.

## References
- [DZone: Build a Least-Privilege Sandbox for AI Agents on Kubernetes](https://dzone.com/articles/kubernetes-ai-agent-security)
- [Kubernetes TokenReview API](https://kubernetes.io/docs/reference/access-authn-authz/token-review/)
- [Kubernetes NetworkPolicies](https://kubernetes.io/docs/concepts/services-networking/network-policies/)

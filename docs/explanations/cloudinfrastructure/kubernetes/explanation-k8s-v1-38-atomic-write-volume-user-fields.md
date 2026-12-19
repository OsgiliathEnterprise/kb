---
title: 'Kubernetes v1.38: Setting File Owner UIDs on configMap, secret, downwardAPI
  and projected Volumes (KEP-5936)'
diataxis: Explanation
domain: cloud-infrastructure
topic: kubernetes
source: kubernetes.io
source_url: https://kubernetes.io/blog/2026/12/18/kubernetes-v1-38-atomic-write-volume-user-fields-beta/
date: 2026-12-19
keywords:
- knowledge-base
- kubernetes
- cloud-infrastructure
- explanations
---
# Kubernetes v1.38: Setting File Owner UIDs on Atomic-Write Volumes (KEP-5936)

Kubernetes v1.38 promoted the **file user-ownership (UID) fields** for `configMap`, `secret`, `downwardAPI` and `projected` volumes to **beta**, enabled by default via the `AtomicWriteVolumeUserFields` feature gate (SIG Storage, KEP-5936; Alpha v1.37 → Beta v1.38 → planned Stable v1.39).

![Diagram: explanation-k8s-v1-38-atomic-write-volume-user-fields.excalidraw](explanation-k8s-v1-38-atomic-write-volume-user-fields.svg) — ownership-resolution chain: item-level `user` beats volume-level `defaultUser`, which beats the root default; projected sources need their own `defaultUser`.

## The problem this solves

Several widely used applications refuse to start unless sensitive files are owned by a specific (non-root) UID:

- **MongoDB replica-set keyfiles** must not be group/world-accessible and must be owned by the mongod user.
- **sshd host keys** (`HostKey` in `sshd_config`) have strict ownership requirements.

Historically, atomic-write volumes (configMap, secret, downwardAPI, projected) always created files **owned by root**. The classic workaround — an `initContainer` running as root doing `chown` — is **impossible under the restricted Pod Security Standard**, which forces every container (including init containers and sidecars) to run non-root and drop all capabilities. Even on unhardened clusters the init-container hack adds maintenance friction.

## How the new fields work

Two new fields control the owner UID:

| Field | Scope | Precedence |
| --- | --- | --- |
| `defaultUser` | volume level — sets owner UID for all data files at creation | beats the root default |
| `user` | item level (`items[].user`) — owner UID of one file | beats `defaultUser` |

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: volume-user-fields-example
spec:
  containers:
  - name: test
    image: busybox:1.28
    command: ['sh', '-c', 'echo "The app is running!" && tail -f /dev/null']
    volumeMounts:
    - name: vol-a
      mountPath: /mnt/volA
    - name: vol-b
      mountPath: /mnt/volB
    - name: vol-c
      mountPath: /mnt/volC
  volumes:
  - name: vol-a
    configMap:
      defaultUser: 1000        # volume-level default owner
      name: cm1
      items:
      - key: foo               # Owner = defaultUser (1000)
        path: foo
      - key: bar               # Owner = user (1001)
        path: bar
        user: 1001
  - name: vol-b
    secret:                    # Owner = defaultUser (1000)
      defaultUser: 1000
      secretName: secret1
  - name: vol-c
    projected:
      sources:
      - secret:
          name: secret2
          items:
          - key: moo           # Owner = root (no field set anywhere on this source)
            path: moo
          - key: baa           # Owner = user (1000)
            path: baa
            user: 1000
```

Key semantics to internalize:

1. **Resolution chain**: item `user` → volume `defaultUser` → root (0). Unset fields stay root-owned, preserving backward compatibility.
2. **`projected` volumes are the gotcha**: `defaultUser` is set per source (e.g. inside the `secret:` source), and items without any field still fall back to root — as the `moo` key shows.
3. Ownership is applied **at file creation time** (atomic write), so there is no post-hoc `chown` window and no root init container involved.

## Why not a `runAsUser` heuristic?

KEP-5936 considered (and rejected for now) automatically deriving the owner UID from the pod's `runAsUser` (extending the existing heuristic used for projected `serviceAccountToken`, `clusterTrustBundle` and `podCertificate`). Rejected because:

- It would silently change the current root-owned default (breaking change) unless made opt-in via something like `podSecurityContext.setAtomicVolumeOwnerFromRunAsUser`.
- It requires all containers to share one `runAsUser`; per-container overrides are complicated and hard to reason about.
- Inconsistent behavior across volume types would confuse users — explicit `user`/`defaultUser` fields are unambiguous.

## Practical checklist

- Running MongoDB keyfiles / sshd host keys on a restricted-PSS cluster on v1.38+? Replace root `chown` init containers with `defaultUser` (or per-item `user`).
- Verify the UID matches the container's actual runtime user (`runAsUser`) — an owned-by-the-wrong-UID file fails the same app checks as root-owned files.
- On beta clusters the gate `AtomicWriteVolumeUserFields` is on by default; expect GA in v1.39, so avoid pinning workarounds that conflict with the fields.

## References

- [Kubernetes blog: v1.38 — A Better Way to Configure File Owner of Volume Files](https://kubernetes.io/blog/2026/12/18/kubernetes-v1-38-atomic-write-volume-user-fields-beta/)
- [KEP-5936: Add user fields to atomic write volumes](https://www.kubernetes.dev/resources/keps/5936/)
- [Volumes docs: User ownership (UID)](https://kubernetes.io/docs/concepts/storage/volumes/#user-ownership-uid)
- [Pod Security Standards — restricted](https://kubernetes.io/docs/concepts/security/pod-security-standards/#restricted)

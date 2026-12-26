---
title: Distribute seccomp profiles as OCI artifacts with Kubernetes v1.38
diataxis: How-to Guide
domain: cloud-native
topic: kubernetes
source: Kubernetes Blog
source_url: https://kubernetes.io/blog/2026/12/22/kubernetes-v1-38-seccomp-profiles-from-oci-registries-alpha/
date: '2026-12-22'
keywords:
- knowledge-base
- kubernetes
- cloud-native
- how-to
---
# Distribute seccomp profiles as OCI artifacts with Kubernetes v1.38

## What changed

Kubernetes v1.38 introduces the alpha `SecurityProfileOCI` feature gate. A Pod can reference a seccomp profile stored in an OCI registry instead of requiring a `Localhost` profile file on every node. The kubelet pulls the profile through a new CRI `PullSecurityProfile` call, and the container runtime merges it with a base profile by intersection: an operation is allowed only when every layer allows it.

![Diagram 1 — howto-oci-seccomp-profiles-from-registries](howto-oci-seccomp-profiles-from-registries-excalidraw-1.svg)

## Prerequisites

- Enable `SecurityProfileOCI` on both the API server and kubelets.
- Use a supporting runtime. At publication, CRI-O v1.38 supports it; containerd support was still in progress.
- Publish profiles with ORAS or the Security Profiles Operator's `spoc push`, and configure registry credentials as you do for image pulls.

> This is an alpha feature. References must be digest-pinned, privileged containers cannot use `type: OCI`, and namespaces enforcing the `baseline` or `restricted` Pod Security Standards currently reject it.

## 1. Publish a seccomp profile

The OCI artifact contains one layer with the profile in the `linux.seccomp` JSON format from the OCI runtime specification. Its config media type is `application/vnd.cncf.seccomp-profile.config.v1+json`.

```shell
oras push --image-spec v1.0 registry.example.com/profiles/app:v1 \
  --config /dev/null:application/vnd.cncf.seccomp-profile.config.v1+json \
  profile.json:application/json
```

ORAS returns the artifact digest. Put that digest in the Pod spec; tags are rejected by the API.

## 2. Reference the profile

The Security Profiles Operator publishes test profiles on `registry.k8s.io`. This example denies `chmod` and allows the other syscalls:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: deny-chmod
spec:
  restartPolicy: Never
  securityContext:
    seccompProfile:
      type: OCI
      oci:
        ref: registry.k8s.io/security-profiles-operator/seccomp-test-profiles@sha256:9b9d6cb98e5c58448c341628db6b20e7c4866abc53fbd5e1f5a938739b26fbe6
  containers:
  - name: test
    image: registry.k8s.io/e2e-test-images/busybox:1.37.0-2
    command:
    - sh
    - -c
    - touch /tmp/file && if chmod 600 /tmp/file; then echo allowed; else echo denied; fi
```

To select a specific base profile, add `oci.baseProfile`. A `Localhost` base names a file installed by the node administrator; `RuntimeDefault` explicitly selects the runtime default.

```yaml
securityContext:
  seccompProfile:
    type: OCI
    oci:
      ref: registry.example.com/profiles/app@sha256:<digest>
      baseProfile:
        type: Localhost
        localhostProfile: profiles/audit.json
```

## 3. Verify the result

```shell
kubectl apply -f deny-chmod.yaml
kubectl logs deny-chmod
kubectl events --for pod/deny-chmod
```

The command prints `denied`. On a node that did not have the profile cached, the events include `SecurityProfilePulled`.

## Failure handling and observability

- A pull failure leaves the Pod `Pending`, emits `SecurityProfilePullFailed`, and retries with backoff.
- Invalid artifacts, oversized profiles, or non-seccomp content produce `SecurityProfileRejected`; retrying cannot fix them.
- The kubelet emits `SecurityProfilePulled` on actual fetches. The `kubelet_security_profile_pull_duration_seconds` histogram records pull duration, cache hits, and failures.
- Profile pulls use the Pod's image-pull credentials. A profile already cached on a node is available to every Pod referencing that digest without a per-Pod credential check; seccomp profiles are not secrets, and registry permissions should not be treated as a security boundary.
- Pulled profiles are removed after they have been unreferenced for longer than the kubelet's `imageMaximumGCAge`; the default of zero disables this cleanup.
- A container restart can trigger another profile pull. A failure then holds back only that container while the rest of the Pod keeps running.
- CRI-O logs `SecurityProfileMergeConstrained` and exposes `container_runtime_crio_security_profile_merges_constrained_total` for merges that remove permissions.
- The scheduler places OCI-profile Pods only on nodes declaring `SecurityProfileOCI`. A Pod with `nodeName` bypasses scheduling, so old or unsupported kubelets can be a serious alpha-version hazard.
- Beta cannot begin before v1.41; SIG Node also plans AppArmor support and a review of per-Pod credential checks for cached profiles.

## Related KB notes

- [KubeCap capability minimization](how-to-kubecap-capability-minimization-in-kubernetes.md) covers workload-specific syscall and capability inference; OCI distribution solves the profile delivery problem rather than profile generation.

## References

- [Kubernetes v1.38: Seccomp profiles from OCI registries (alpha)](https://kubernetes.io/blog/2026/12/22/kubernetes-v1-38-seccomp-profiles-from-oci-registries-alpha/) — original RSS article
- [KEP-6061: OCI Artifact-Based Security Profile Distribution](https://www.kubernetes.dev/resources/keps/6061/)
- [Restrict a Container's Syscalls with seccomp](https://kubernetes.io/docs/tutorials/security/seccomp/)
- [ORAS documentation](https://oras.land/)
- [CRI-O support PR](https://github.com/cri-o/cri-o/pull/10382)
- [containerd support PR](https://github.com/containerd/containerd/pull/14517)

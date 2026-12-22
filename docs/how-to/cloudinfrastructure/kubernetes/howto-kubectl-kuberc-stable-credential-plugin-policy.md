---
title: Configure kubectl user preferences with kuberc on Kubernetes 1.38
diataxis: How-to Guide
domain: cloud-infrastructure
topic: kubernetes
source: kubernetes io
source_url: https://kubernetes.io/blog/2026/12/21/kubernetes-v1-38-kubectl-kuberc-stable/
date: 2026-12-22
keywords:
- knowledge-base
- kubernetes
- cloud-infrastructure
- how-to
---
# Configure kubectl user preferences with kuberc on Kubernetes 1.38

Kubernetes 1.38 makes **kubectl user preferences (`kuberc`) stable**. A `kuberc` file lets each user opt into safer kubectl behavior without changing cluster-wide scripts. It supports command aliases, default flag values, and a policy for executable credential plugins. Unlike `kubeconfig`, it does not contain cluster addresses, usernames, or passwords.

On Linux and POSIX systems the default file is `$HOME/.kube/kuberc`; on Windows it is `%USERPROFILE%\.kube\kuberc`. Use `--kuberc` or the `KUBERC` environment variable to select another path. To disable kuberc temporarily, use `KUBERC=off`; the docs also describe disabling the `KUBECTL_KUBERC` feature gate with `KUBECTL_KUBERC=false`.

## 1. Check the kubectl version and inspect the file

Use kubectl 1.38 or later. Inspect the current preferences, or accept the prompt to generate a recommended file:

```bash
kubectl version --client
kubectl kuberc view
```

The generated recommended defaults use server-side apply and interactive deletion:

```yaml
apiVersion: kubectl.config.k8s.io/v1
kind: Preference
defaults:
- command: apply
  options:
  - default: "true"
    name: server-side
- command: delete
  options:
  - default: "true"
    name: interactive
```

## 2. Add an alias or a default option

Create a shorthand for JSON output:

```bash
kubectl kuberc set --section aliases --name gj --command get --option output=json
```

Then `kubectl gj` runs `kubectl get` with `output=json` by default. Set the two recommended defaults explicitly with:

```bash
kubectl kuberc set --section defaults --command apply --option server-side=true
kubectl kuberc set --section defaults --command delete --option interactive=true
```

## 3. Restrict executable credential plugins

Credential plugins execute binaries that acquire authentication credentials. The available policies are:

- `AllowAll`: no restrictions; this is also the behavior when the policy is unset or empty.
- `DenyAll`: prevent every exec credential plugin from running.
- `Allowlist`: permit only plugins matching an explicit allowlist entry.

Deny all plugins:

```bash
kubectl kuberc set --section credentialplugin --policy DenyAll
```

Allow only specific plugins:

```bash
kubectl kuberc set --section credentialplugin \
  --policy Allowlist \
  --allowlist-entry command=my-trusted-binary \
  --allowlist-entry command=/usr/local/bin/my-other-trusted-binary
```

Equivalent YAML:

```yaml
apiVersion: kubectl.config.k8s.io/v1
kind: Preference
credentialPluginPolicy: Allowlist
credentialPluginAllowlist:
  - command: my-trusted-binary
  - command: /usr/local/bin/my-other-trusted-binary
```

## 4. Validate the security-sensitive settings

- An `Allowlist` policy requires a nonempty `credentialPluginAllowlist`; an allowlist supplied with another policy is a configuration error.
- Use the `command` field. The older `name` alias is deprecated and is removed at GA; supplying both `name` and `command` is an error.
- A basename is resolved through `PATH`. A full path pins the executable location more precisely, but symlinks are not resolved for allowlist matching.
- `DenyAll` can break managed Kubernetes providers that rely on exec plugins. The Kubernetes blog recommends `DenyAll` as the simplest option; where a managed provider requires an exec plugin, prefer an explicit `Allowlist` containing the provider's required plugins and test the authentication workflow before rollout.
- Older kubectl releases may not honor a `kubectl.config.k8s.io/v1` file. Do not assume a policy is enforced merely because the file exists.

For preference-related debugging, run kubectl with increased verbosity, for example `kubectl -v=5 get pods`.

## Related

- [Kubernetes v1.38 Sneak Peek: CRI cgroup Driver, kuberc GA, Pod-Level Resources, DRA Partitions](../../../explanations/cloudinfrastructure/kubernetes/explanation-k8s-v1-38-sneak-peek-breaking-changes.md)

The v1.38 blog source for this note announces kuberc as stable, while the current reference page still labels kuberc **beta since v1.34** and the credential-plugin policy **beta since v1.35**. Use the v1.38 blog and the `kubectl.config.k8s.io/v1` API reference for release-specific guidance, and re-check the docs page during upgrades.

## References

- [Kubernetes blog: kubectl user preferences (kuberc) are now stable](https://kubernetes.io/blog/2026/12/21/kubernetes-v1-38-kubectl-kuberc-stable/)
- [Kubernetes documentation: Kubectl user preferences (kuberc)](https://kubernetes.io/docs/reference/kubectl/kuberc/)
- [Kubernetes API reference: kuberc v1](https://kubernetes.io/docs/reference/config-api/kuberc.v1/)

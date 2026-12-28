---
title: 'Personal AI Software Factory: k3s, Forgejo, Argo CD, and Least-Privilege Agent
  Access'
diataxis: Explanation
domain: cloud-infrastructure
topic: agent-platforms
source: HackerNews
source_url: https://obryant.dev/p/little-software-factory/
date: 2026-12-28
keywords:
- knowledge-base
- agent-platforms
- cloud-infrastructure
- explanations
---
# Personal AI Software Factory: k3s, Forgejo, Argo CD, and Least-Privilege Agent Access

The source is a first-person description of a personal "vibe coding" workflow rather than a prescriptive tutorial. It reports a home-server setup built around k3s, Forgejo, Incus, Argo CD, and Tailscale. The architecture is useful because it separates agent proposal from human-controlled deployment.

## Components and data flow

- A physical home server runs a **single-node k3s** cluster.
- **Forgejo** hosts the application repositories and a separate `homelab` repository containing cluster configuration.
- A single **Incus** container provides the agent development environment. It is signed in to a second Forgejo account with **read-only access** to Git repositories. Agents can fork repositories and submit pull requests, but cannot merge or deploy them.
- **Forgejo CI workflows and Argo CD** deploy applications when a pull request is merged to `main`. Merging `homelab` to `main` updates the cluster itself.
- Personal devices, the dev container, and cluster services are connected through **Tailscale**, so Forgejo and other applications are not exposed to the public internet.
- Cluster volumes are backed up to **DigitalOcean Spaces** object storage. A `t3` daemon runs inside the dev container so the author can interact with agents remotely, mostly from an Android tablet.

The resulting flow is: agent reads/forks a repository and opens a PR; a human reviews and merges; Forgejo CI and Argo CD reconcile the desired state; merging `homelab` similarly updates cluster configuration.

## Security and operational properties

The most important boundary is least privilege at the Git layer. Read-only repository access prevents an agent from directly merging or deploying changes. The merge-to-main event is the deployment trigger, which makes the human review step explicit and auditable through Git history. Tailscale reduces public attack surface, and object-storage backups provide an off-server copy of cluster volumes.

The source also identifies limitations: the single-node/single-container layout has no built-in redundancy, observability tooling is still missing, and the author has not packaged the whole setup for easy installation on a fresh machine. These are properties of the reported personal setup, not claims about a production-grade reference architecture.

![Personal AI software factory with read-only agent Git access and GitOps deployment](explanation-personal-ai-software-factory-gitops.svg)

## Related notes

- [Cloudflare Artifacts: repo-per-task Git storage for AI agents](explanation-cloudflare-artifacts-agent-git-repos.md)
- [CI/CD workflow design patterns, including GitOps and Argo CD](../../developertoolspractices/cicdpatterns/explanation-reference-cicd-workflow-design-patterns.md)

## References

- [Original article: My little software factory](https://obryant.dev/p/little-software-factory/)
- [k3s official project](https://k3s.io/)
- [Forgejo official project](https://forgejo.org/)
- [Argo CD official project](https://argoproj.github.io/cd/)
- [Incus official project](https://linuxcontainers.org/incus/)
- [Tailscale official project](https://tailscale.com/)

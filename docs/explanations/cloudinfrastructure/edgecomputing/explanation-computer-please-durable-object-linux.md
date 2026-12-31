---
title: 'Computer Please: a SSH-accessible Linux machine in a Cloudflare Durable Object'
diataxis: Explanation
domain: cloud-infrastructure
topic: edge-computing
source: HackerNews
source_url: https://computerplease.dev/
date: '2026-12-31'
keywords:
- knowledge-base
- edge-computing
- cloud-infrastructure
- explanations
---
# Computer Please: a SSH-accessible Linux machine in a Cloudflare Durable Object

Computer Please exposes a small Linux environment through `ssh ssh.computerplease.dev` on port 22. Any username works; the SSH public key fingerprint selects the private machine. The site gives this key-generation command:

```bash
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519 -N ""
```

![Computer Please architecture](computer-please-durable-object.svg)

## Architecture

1. A Cloudflare Worker verifies the SSH key and routes the connection using its fingerprint.
2. The Durable Object runs **unkernel**, a Linux kernel compiled to WebAssembly, with **kwemu** emulating aarch64.
3. The guest provides Alpine, Bash, outbound internet, and a persistent SQLite-backed disk.
4. A coding agent runs on Workers AI in the same Durable Object but **outside the VM**. The model and its credentials do not enter the guest; the agent is exposed as commands such as `agent "create hello.sh"` and `agent -c "..."`.

The site reports limits of **30 prompts per hour and 150 per day per machine**. The same key gets the same disk; a different key gets a separate disk; sharing the private key shares the machine.

This extends the architecture in [unkernel: A Real Linux Kernel Compiled to WebAssembly](../../developertoolspractices/browserinternals/explanation-unkernel-linux-kernel-webassembly.md) into a remotely accessible, agent-controlled environment. The service claims were not independently tested during this KB update.

## References

- [Original Computer Please site](https://computerplease.dev/)
- [unkernel source repository](https://github.com/pithings/unkernel)
- [Cloudflare Durable Objects documentation](https://developers.cloudflare.com/durable-objects/)
- [Cloudflare Workers AI documentation](https://developers.cloudflare.com/workers-ai/)

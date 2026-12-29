---
title: Enabling UFW on a Remote Ubuntu Server Without SSH Lockout — Command Order,
  Port Checks, and the Docker Bypass
diataxis: How-to Guide
domain: security-privacy
topic: network-security
source: DEV.to Tech News
source_url: https://dev.to/bigdomainhost/ufw-without-the-lockout-the-order-of-commands-that-matters-3k82
date: '2026-12-16'
keywords:
- knowledge-base
- network-security
- security-privacy
- how-to
---
# Enabling UFW on a Remote Ubuntu Server Without SSH Lockout — Command Order, Port Checks, and the Docker Bypass

UFW has exactly one way to hurt you on a remote server: **enabling it before it knows about SSH**. Once enabled, the default policy denies every incoming connection — and your live SSH session is the first thing to go. The fix is not a clever rule; it is the **order of operations**: allow first, enable second, verify from a second terminal third.

![UFW INPUT path vs Docker's FORWARD bypass](ufw-docker-packet-paths.svg)

## Step 0 — Verify the port sshd actually uses

Most lockouts happen because the `OpenSSH` profile only covers `22/tcp`, but sshd listens elsewhere:

```bash
sudo ss -tlnp | grep -E 'sshd|systemd'
sudo sshd -T | grep -i '^port'     # authoritative: sshd's own view
```

If it says `2222`, allow that port instead of `OpenSSH`.

## The five commands, in this order

```bash
sudo ufw status verbose          # 1. where you start (fresh Ubuntu: Status: inactive)
sudo ufw allow OpenSSH           # 2. SSH first, while the firewall is still off
sudo ufw --dry-run enable        # 3. optional: print what would be applied
sudo ufw enable                  # 4. answer y to the SSH warning
sudo ufw status verbose          # 5. confirm
```

**Then the step people skip — open a second terminal and log in again before closing the first session:**

```bash
ssh -v user@203.0.113.10
```

If the new login fails, you still have a working session to fix the rule from. Same procedure on Ubuntu 24.04 (ufw 0.36.2) and 22.04 (ufw 0.36.1).

**Why the order works:** UFW accepts rules while inactive, so the allow is loaded *before* anything is blocked. Enabling flushes UFW's chains (which can drop existing connections), but with the SSH rule already in place, port 22 is open again the instant the firewall comes up — that is exactly what the `Command may disrupt existing ssh connections` prompt warns about.

## Rule variants worth knowing

```bash
sudo ufw allow 2222/tcp                                    # non-standard SSH port
sudo ufw allow proto tcp from 203.0.113.7 to any port 22   # single source IP
sudo ufw limit OpenSSH                                     # throttle: deny IP with 6+ conns / 30 s
```

Caveats: restrict SSH to one IP only if that IP is static (home/mobile IPs change — keep a provider console or bastion as a second way in); `limit` can trip deploy tools that open SSH sessions in bursts. Key-only login does more for SSH than either rule.

## Moving SSH to a new port without losing access

Same principle, longer sequence: **allow the new port → switch sshd → log in on the new port from a second terminal → only then delete the old rule.**

```bash
sudo ufw status numbered
sudo ufw delete allow OpenSSH    # delete by rule TEXT: removes the (v6) copy too
```

Deleting by *number* removes one line only — an IPv6 duplicate can stay behind, and numbers shift after every delete.

## Two gaps UFW does not cover

### 1. The provider firewall in front

Most VPS/cloud providers filter traffic before it reaches the VM; a port must be open in **every layer**. When `ufw status` says ALLOW but traffic still doesn't arrive, look upstream first (cloud firewall / security group).

### 2. Docker bypasses UFW entirely

Docker's own docs state Docker and UFW are **incompatible by default**. `docker run -p 8080:80` installs a DNAT rule in the `nat` table's `PREROUTING`: the destination is rewritten to the container IP *before* the routing decision, so the packet goes through the `FORWARD` chain — never the `INPUT` chain where UFW keeps its rules. Worse, Docker chains are jumped to at the top of `FORWARD` before `ufw-before-forward`:

```
-A FORWARD -j DOCKER-USER
-A FORWARD -j DOCKER-FORWARD
-A FORWARD -j ufw-before-logging-forward   # too late
```

So `ufw status` can say "deny incoming" while a published container port answers the whole internet. Fixes, in order of preference:

1. **Publish on loopback / don't publish** — only the reverse proxy should bind `0.0.0.0:80,443`:
   ```bash
   docker run -d -p 127.0.0.1:8080:80 nginx
   sudo ufw allow 80,443/tcp
   ```
   In Compose, same-network services reach each other by service name with no `ports:` entry at all. (Pre-Docker 28.0 caveat: layer-2 neighbours could still reach `127.0.0.1`-published ports — keep Docker current.)
2. **Provider firewall in front** — nothing Docker writes on the host affects it.
3. **Rules in the `DOCKER-USER` chain** — Docker jumps to it first and leaves its contents alone. Because DNAT has already rewritten the destination, you must match the **original** published port with conntrack:
   ```bash
   # established replies first, or containers lose their own outbound connections
   sudo iptables -I DOCKER-USER -m conntrack --ctstate RELATED,ESTABLISHED -j RETURN
   sudo iptables -I DOCKER-USER -i eth0 -p tcp \
     -m conntrack --ctorigdstport 8080 --ctdir ORIGINAL ! -s 203.0.113.10 -j DROP
   ```
   A plain `--dport 8080` rule there is a trap — it never matches (port already rewritten). These rules are in-memory: persist them with a systemd unit that runs after `docker.service`, and repeat with `ip6tables` for IPv6. (The experimental Docker 29 nftables backend has no `DOCKER-USER` chain.)

Audit what's actually exposed:

```bash
sudo docker ps --format 'table {{.Names}}\t{{.Ports}}'   # 0.0.0.0:5432-> means public
nc -zv -w 3 your-server 5432                              # test FROM ANOTHER MACHINE
```

## If you are already locked out

Use a console that doesn't depend on SSH (provider web/serial console):

```bash
sudo ufw allow 22/tcp     # or your real port
# or, temporarily:
sudo ufw disable          # also stops it starting at boot; re-enable afterwards
```

And **avoid `ufw reset`** as a tidy-up: it disables the firewall and restores installation defaults — removing your SSH allow rule too.

**Takeaway:** allow → enable → test from a second terminal, in that order; never close the session you are working in until a fresh login succeeds. Remember UFW only guards the `INPUT` chain — Docker, and the provider firewall, are separate problems.

## References

- [Original article: UFW without the lockout (DEV.to)](https://dev.to/bigdomainhost/ufw-without-the-lockout-the-order-of-commands-that-matters-3k82)
- [Docker docs: Packet filtering and firewalls (Docker + ufw incompatibility)](https://docs.docker.com/engine/network/packet-filtering-firewalls)
- [Docker docs: Docker with iptables — DOCKER-USER chain and conntrack matching](https://docs.docker.com/engine/network/firewall-iptables)
- [Docker Bypasses UFW: Why It Happens and How to Fix It (packet-walkthrough with counters)](https://milanjovanovic.tech/blog/docker-bypasses-ufw)
- [UFW says deny, but your Docker port is still open (DEV.to)](https://dev.to/uptimegremlin/ufw-says-deny-but-your-docker-port-is-still-open-3aie) — published-port audit commands, loopback/LAN binding, host-network containers, and DOCKER-USER conntrack matching

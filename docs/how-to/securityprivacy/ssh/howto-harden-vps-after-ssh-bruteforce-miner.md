---
title: Harden a VPS After an SSH Brute-Force Crypto-Miner Compromise
diataxis: How-to Guide
domain: security-privacy
topic: ssh
source: DEV.to Tech News
source_url: https://dev.to/igor_rakov_3d397069722c96/an-unresponsive-vps-was-a-crypto-miner-dropped-through-a-brute-forced-ssh-login-3ak
date: 2026-12-10
keywords:
- knowledge-base
- ssh
- security-privacy
- how-to
---
# Harden a VPS After an SSH Brute-Force Crypto-Miner Compromise

Real incident: a self-hosted VPS became unresponsive; `top` showed a process named `/tmp/mysql` burning **381% CPU and 2.4 GB RAM** — not MySQL, but a crypto miner dropped through a **brute-forced SSH password login**. Three doors were open: `PermitRootLogin yes`, password authentication enabled, no brute-force protection. Logs showed 30+ failed SSH attempts per hour from rotating IPs until one weak credential fell.

This is the full remediation + hardening sequence (took ~2 hours end to end).

## 1. Detect and kill the miner

```bash
top                      # or: ps aux --sort=-%cpu | head
kill -9 <PID>
rm -f /tmp/mysql         # delete the masquerading binary; check /tmp, /var/tmp, ~/.cache
```

Masquerading as a familiar daemon name in a world-writable path (`/tmp/...`) is the classic pattern — a real `mysqld` never runs from `/tmp`.

## 2. Lock SSH to keys (removes the attack surface entirely)

In `/etc/ssh/sshd_config`:

```text
PermitRootLogin prohibit-password
PasswordAuthentication no
```

Then `systemctl reload sshd` — **keep your current session open** while verifying a new key-based login from a second terminal. No password = nothing left to brute-force.

## 3. fail2ban with real teeth

- Ban time raised from 1 hour to **24 hours** for the `sshd` jail.
- Add a `recidive` jail: repeat offenders are banned for **a week**.

The `recidive` jail ships with fail2ban but is disabled by default. In `/etc/fail2ban/jail.local` (defaults verified against upstream `config/jail.conf` on 2026-12-10):

```ini
[sshd]
enabled = true
bantime = 24h

[recidive]
enabled  = true
filter   = recidive
logpath  = /var/log/fail2ban.log     ; watches fail2ban's own log
banaction = %(banaction_allports)s   ; repeat offenders lose ALL ports, not just 22
bantime  = 1w
findtime = 1d
```

Within one week the box had blocked **44 IPs across 15,678 failed attempts** — the brute-force noise never stops, it just stops mattering.

## 4. Rootkit sweep

```bash
rkhunter --check    # 498 rootkits in its database; 0 found in this incident
```

Confirms nothing else was hiding after the miner was removed.

## 5. Automatic patching

Enable `unattended-upgrades` so the next SSH or kernel CVE patches itself instead of waiting for an operator to notice.

## Further hardening (2026 guidance, added 2026-12-10)

The five steps above close the doors this incident used; current hardening guides recommend these additional layers on any internet-facing box:

- **Kill the remaining negotiation surface** in `sshd_config`: disable legacy algorithms explicitly (`KexAlgorithms`, `Ciphers`, `MACs` restricted to modern curves/ciphers), set `MaxAuthTries` low (3–4), a short `LoginGraceTime`, and `KbdInteractiveAuthentication no` alongside `PasswordAuthentication no` — keyboard-interactive is a password path many configs miss.
- **Allow-list who can log in**: `AllowUsers`/`AllowGroups` so a leaked account on a service user can never authenticate, and `PermitRootLogin no` outright if you sudo from a named user.
- **FIDO2/U2F security keys as a second factor** (`security-key` in `PublicKeyAuthentication`, e.g. `sk-ed25519` keys): 2026 guides treat hardware-key SSH as the gold standard because stolen `~/.ssh` alone no longer authenticates — the private key never leaves the token.
- **Certificate authorities over authorized_keys sprawl**: for more than a handful of users/servers, sign user keys with `ssh-keygen -s` (short-lived principals) instead of hand-managing `authorized_keys` on every VPS.
- **Rate-limit before sshd even sees the connection**: `ufw limit 22/tcp` (or iptables `hashlimit`) caps connection attempts at the firewall; fail2ban bans after, this throttles during.

## Verified before/after

| Metric | Before | After |
|---|---|---|
| CPU idle | 0% | 79% |
| Load average | 6.06 | 1.54 |
| Free RAM | 1.5 GB | 3.9 GB |

## Lesson

A cheap VPS exposed to the internet is a target the moment it boots. Every fix above is day-one hygiene: key-only SSH, no root password logins, fail2ban, auto-updates — do it **before** the miner finds you.

![Incident remediation pipeline](howto-harden-vps-after-ssh-bruteforce-miner.svg)

## References

- [An unresponsive VPS was a crypto miner, dropped through a brute-forced SSH login (DEV.to)](https://dev.to/igor_rakov_3d397069722c96/an-unresponsive-vps-was-a-crypto-miner-dropped-through-a-brute-forced-ssh-login-3ak)
- [Full write-up with configs (igornews.com)](https://igornews.com/2026/11/08/ssh-brute-force-crypto-miner-vps-hardening/)
- [fail2ban upstream `config/jail.conf` (recidive defaults)](https://github.com/fail2ban/fail2ban/blob/master/config/jail.conf)
- SSH Hardening in 2026 / SSH Security in 2026 guides (FIDO2, algorithm negotiation, defense-in-depth layers; SearXNG 2026-12-10)

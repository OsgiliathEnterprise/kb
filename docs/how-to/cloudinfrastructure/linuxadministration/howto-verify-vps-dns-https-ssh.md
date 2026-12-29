---
title: Verify DNS, HTTPS, and SSH after setting up a VPS
diataxis: How-to Guide
domain: cloud-infrastructure
topic: linux-administration
source: DEV.to Tech News
source_url: https://dev.to/lingwei_zheng_297dc7de04d/verify-dns-https-and-ssh-after-setting-up-a-vps-245h
date: '2026-12-29'
keywords:
- knowledge-base
- linux-administration
- cloud-infrastructure
- how-to
---
# Verify DNS, HTTPS, and SSH after setting up a VPS

A VPS can accept SSH while its website resolves to an old machine. A reverse proxy can return a healthy page while the administrator cannot sign in. Verify each path independently and record the network from which each test ran.

The examples below use a controlled staging hostname, an approved SSH alias, a trusted host key, and a `/healthz` endpoint expected to return HTTP 200. Replace the placeholders before running them against live infrastructure.

## 1. Record the intended answers

Write down the web hostname, expected public IPv4 and IPv6 addresses or edge provider, health endpoint, and SSH alias. If HTTPS is behind a CDN, public DNS addresses may legitimately belong to the CDN. Keep the SSH destination and allowed source network separate from the web endpoint.

Check what the workstation's system resolver returns, including possible hosts-file or VPN DNS effects:

```bash
WEB_HOST=staging.example.com
python3 - "$WEB_HOST" <<'PY'
import socket
import sys

host = sys.argv[1]
try:
    results = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
except socket.gaierror as error:
    raise SystemExit(f"Resolution failed for {host}: {error}")

for family, address in sorted({(family, address[0])
                               for family, _, _, _, address in results}):
    print("IPv6" if family == socket.AF_INET6 else "IPv4", address)
PY
```

Compare every returned address with the deployment plan. One stale address can cause intermittent failures even when another address is correct.

## 2. Check HTTPS under the real hostname

Keeping the hostname in the URL allows curl to validate the certificate for that name:

```bash
curl --silent --show-error --fail --max-time 8 \
  --output /dev/null \
  --write-out 'remote=%{remote_ip} status=%{http_code} total=%{time_total}s\n' \
  "https://$WEB_HOST/healthz"
```

Require both a successful curl exit and status `200`. A redirect can produce a successful curl exit without proving that the expected endpoint is healthy. Record the remote IP and note when a proxy is the actual remote endpoint.

Repeat with `-4` and `-6` when both address families are intended and available. If DNS succeeds but certificate verification fails, compare the served certificate and hostname with the planned endpoint; do not disable verification to make the check pass.

## 3. Verify the administrator path

Inspect the effective SSH configuration first:

```bash
SSH_ALIAS=staging-vps
ssh -G "$SSH_ALIAS" | awk '$1 ~ /^(hostname|user|port|proxyjump)$/ { print }'
```

Look for an unexpected user, port, hostname, or jump host. Then test a non-mutating command with strict host-key checking:

```bash
ssh -o BatchMode=yes -o ConnectTimeout=5 -o StrictHostKeyChecking=yes \
  "$SSH_ALIAS" true
```

If the host-key check fails, stop and compare the fingerprint through a trusted management console or another verified channel. A mismatch can indicate a rebuild or an unexpected destination. After the host key is verified, a permission error points toward the account, key, or host policy; a timeout warrants checking the route and approved ingress rules.

## 4. Make the handover repeatable

Save the timestamp, test network, resolved addresses, HTTPS status, SSH result, and exact hostname tested. Record incomplete checks explicitly, such as IPv6 pending because the workstation has no IPv6 route. Omit secrets and redact private infrastructure identifiers from evidence shared outside the team.

Repeat the checks after DNS moves, certificate renewals, and server rebuilds.

## References

- [Original DEV.to walkthrough — Verify DNS, HTTPS, and SSH after setting up a VPS](https://dev.to/lingwei_zheng_297dc7de04d/verify-dns-https-and-ssh-after-setting-up-a-vps-245h)
- [Python documentation — socket.getaddrinfo](https://docs.python.org/3/library/socket.html#socket.getaddrinfo)
- [curl documentation — command-line options](https://curl.se/docs/manpage.html)
- [OpenSSH client manual — ssh](https://man.openbsd.org/ssh)

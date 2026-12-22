---
title: 'Emergency Response to Critical PHP RCE (CVE-2026-109618 / CVE-2026-109619):
  Audit, Patch Window, and the Offline Switch'
diataxis: How-to Guide
domain: security-privacy
topic: web-security
source: DEV.to Tech News
source_url: https://dev.to/slabb/a-92-unauthenticated-rce-in-php-the-audit-the-patch-window-and-the-offline-switch-51l7
date: 2026-12-21
keywords:
- knowledge-base
- web-security
- security-privacy
- how-to
---
# Emergency Response to Critical PHP RCE (CVE-2026-109618 / CVE-2026-109619): Audit, Patch Window, and the Offline Switch

On 2026-10-21 the PHP security team released fixes for **two critical vulnerabilities rated 9.2 on CVSS v4.0** — both can allow unauthenticated remote code execution in the PHP runtime itself (not a plugin or framework bug). PHP's advisory says **all PHP installations serving web requests** are at risk, including PHP-FPM, Apache `mod_php`, `php-cgi`, FrankenPHP and LiteSpeed; the risk is highest for `mod_php`, where a demonstrated exploit can trigger before application code runs.

Agency guidance at the time:

- **CERT-EU** (advisory 2026-018): prepare for **immediate patching**; organizations unable to patch should **take affected sites offline**.
- **ACSC** (Australia): identify every PHP system, prepare to patch, and monitor for exploitation. Its October statement was *not aware of active exploitation* — that was a time-stamped status, not a permanent guarantee.
- **GoDaddy / Huntress / Scope**: code execution over the internet can lead to data theft, defacement, or full system compromise.

The October fixed releases were **PHP 8.5.12, 8.4.27, 8.3.36 and 8.2.35**. PHP 8.1 and older no longer receive updates from the PHP project; some distributions and LTS vendors provide backports. The project published minimal source backports for PHP 7.4, 8.0 and 8.1. The two root causes are now public:

- **CVE-2026-109618 / GHSA-w8hw-w9fx-j79w** — out-of-memory handling can interrupt PHP while internal request data is only partially initialized; request cleanup can then treat invalid data as valid.
- **CVE-2026-109619 / GHSA-6wmf-4rv5-p3rp** — request-owned internal state can survive after its backing memory is freed; a later request on the same worker can use that stale state before normal initialization resets it.

**2026-12-21 status:** PHP's archive lists **8.2.37, 8.3.38, 8.4.29, 8.5.14 and 8.6.1** as the 17 December security releases. Use those current releases or the corresponding current packages from your Linux/LTS vendor; the October versions above are the original fixes for this incident, not a reason to stay on older patch levels.

## Why this is different

WAF rules, input validation, and hardening checklists are all PHP *executing your defense*. An unauthenticated RCE in the runtime is an attack on the layer that decides what "executing" means — the runtime is the ground the controls stand on.

## Step 1: The inventory — find every PHP you control

```bash
# what's installed (Debian/Ubuntu and RHEL families)
dpkg -l | grep -E "php[0-9.]*-" | awk '{print $2, $3}'
rpm -qa | grep -E "^php" | sort

# what actually executes, and since when
php -v 2>/dev/null; php-fpm -v 2>/dev/null

# every PHP binary on disk, including the ones a panel installed years ago
sudo find / -name "php*" -type f -perm -111 2>/dev/null | grep -vE "/proc|/sys" | head -20
```

That last command is especially important for forgotten PHP 5.6 installations in panel directories: unsupported versions may receive only vendor backports, so confirm the package source before assuming you are patched.

## Step 2: The exposure — what faces the internet right now

```bash
# php-fpm sockets and pools
ss -tlnp | grep -E "php|9000"
# every vhost routing to PHP
grep -rE "php|fastcgi" /etc/nginx/sites-enabled/ /etc/apache2/sites-enabled/ 2>/dev/null | wc -l
```

## Step 3: The watch — monitor for attempts against unpatched assets

The vulnerability details are public now. For assets still waiting to patch, watch for exploitation attempts and unusual request patterns:

```bash
# requests hitting PHP endpoints, last hour, with response codes
awk -v d="$(date -d '1 hour ago' '+%d/%b/%Y:%H:%M')" '$0 ~ d' /var/log/nginx/access.log \
  | grep -E "\.php" | awk '{print $1, $9}' | sort | uniq -c | sort -rn | head
```

Spikes of POSTs to `.php` paths on sites with no PHP forms, or 200s from paths that should 404, can indicate active probing; correlate them with patch status and current vendor advisories.

## Step 4: Patch now

```bash
sudo apt update && sudo apt install --only-upgrade "php*"
sudo systemctl restart php8.3-fpm   # your version
php -v                                # confirm the current fixed release
```

For the original October incident, the minimum fixed versions were 8.5.12 / 8.4.27 / 8.3.36 / 8.2.35. On 2026-12-21, prefer the newer December security releases listed above or your vendor's current backported packages.

## Step 5: The offline switch — for assets you cannot patch

```bash
sudo systemctl stop php8.3-fpm
# serve a static maintenance page with no PHP in the path:
# nginx: return 503 with a maintenance root; the runtime is out of the request path entirely.
```

Stopping `php-fpm` removes the runtime from the request path — no PHP executing, no PHP vulnerability executing. Crudest control available, and the one CERT-EU explicitly endorsed for the unpatchable.

## Decision tree

- **Can patch now** → install the current fixed release or vendor backport, restart workers, and verify with `php -v`.
- **Cannot patch** → use the offline switch or remove the asset from the internet edge; partial configuration mitigations only reduce specific attack paths.
- **Don't know if you're exposed** → run the inventory commands; that is the prerequisite for patching quickly.

## Official partial mitigations (not a substitute for updating)

PHP says an update is the only complete solution. If updating must wait, its October advisory recommends:

- **CVE-2026-109618:** set `memory_limit=-1` at a server/pool level that applications cannot override; use a low `post_max_size`; enforce decoded request-size, field, multipart, header and nesting limits at the web server/proxy, including requests without a usable `Content-Length`; use a container or cgroup limit as an availability boundary. Do **not** substitute `RLIMIT_AS` or `RLIMIT_DATA`, which can trigger the vulnerable allocation-failure path.
- **CVE-2026-109619:** set `session.upload_progress.enabled=0` in configuration applied before request parsing and restart every worker; on PHP 8.5 also set `fatal_error_backtraces=0` and restart. Remove invalid/deprecated per-request settings that emit diagnostics before initialization; hiding diagnostics with `error_reporting`, `display_errors` or `@` does not help.

Honest limit: the inventory tells you *where* PHP runs; the vendor advisory determines whether your exact configuration is exposed. None of the partial mitigations makes an unpatched installation safe.

## References

- [A 9.2 unauthenticated RCE in PHP: the audit, the patch window, and the offline switch (DEV.to)](https://dev.to/slabb/a-92-unauthenticated-rce-in-php-the-audit-the-patch-window-and-the-offline-switch-51l7)
- [CERT-EU security advisory 2026-018: Critical Vulnerabilities in PHP](https://cert.europa.eu/publications/security-advisories/2026-018/)
- [The Hacker News: PHP2Shell — two unpatched critical PHP RCE flaws (CVE-2026-109618, CVE-2026-109619)](https://thehackernews.com/2026/10/php2shell-two-unpatched-critical-php.html)
- [PHP official advisory: Critical remote code execution vulnerabilities, update now (2026-10-21)](https://www.php.net/archive/2026.php#2026-10-21-5)
- [GHSA-w8hw-w9fx-j79w — CVE-2026-109618](https://github.com/php/php-src/security/advisories/GHSA-w8hw-w9fx-j79w)
- [GHSA-6wmf-4rv5-p3rp — CVE-2026-109619](https://github.com/php/php-src/security/advisories/GHSA-6wmf-4rv5-p3rp)
- [PHP News Archive 2026 — October fixes and December security releases](https://www.php.net/archive/2026.php)

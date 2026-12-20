---
title: 'HTTPS for a Telegram Bot Webhook: certbot Renewal and What Breaks'
diataxis: How-to Guide
domain: security-privacy
topic: tls-ssl
source: DEV.to Tech News
source_url: https://dev.to/mamalubitlal/https-for-a-bot-webhook-certbot-renew-and-what-breaks-13a3
date: 2026-12-20
keywords:
- knowledge-base
- tls-ssl
- security-privacy
- how-to
---
# HTTPS for a Telegram Bot Webhook: certbot Renewal and What Breaks

The classic symptom: the webhook works for a week, then the bot goes quiet. The
process is alive, the log is clean, and Telegram reports a delivery error. Nine
times out of ten the certificate expired — Telegram validates the certificate
on **every delivery** and silently sends nothing to an address it cannot trust.

## Telegram's hard requirements (verified against the Bot API docs)

- HTTPS only, and only on ports **443, 80, 88 or 8443** — others are refused.
- TLS 1.2 or newer with a **real, trusted certificate**; self-signed is never accepted.
- The name in the certificate must match the webhook address — `www.example.com`
  and `example.com` are two different names (CN or SAN must match).
- Nothing else is needed: no IP allowlist, no special port, no paid certificate.

## Step 1 — Get the certificate

If the bot already sits behind nginx, the nginx plugin is the short way:

```bash
apt install certbot python3-certbot-nginx
certbot --nginx -d bot.example.com
```

certbot writes the SSL lines into the config and reloads nginx. Check the config
now has `listen 443 ssl` and the certificate path. Without nginx you can use
standalone mode, but then **port 80 must be free during renewal** — the thing
that breaks most often.

## Step 2 — Test the renewal, do not hope

certbot installs a systemd timer that runs twice a day and renews 30 days before
expiry. The check takes a minute:

```bash
systemctl list-timers | grep certbot
certbot renew --dry-run
```

`--dry-run` runs the whole flow against the Let's Encrypt **staging** server and
leaves the real certificate alone. If this passes, the real renewal passes too.

## Step 3 — Reload nginx after renewal

The file on disk is new, but nginx keeps the old certificate in memory. Without a
reload it serves the stale (soon expired) certificate. Use a deploy hook so you
never depend on memory:

```bash
echo 'systemctl reload nginx' > /etc/letsencrypt/renewal-hooks/deploy/reload-nginx.sh
chmod +x /etc/letsencrypt/renewal-hooks/deploy/reload-nginx.sh
```

The hook runs after every successful renewal.

## Step 4 — Verify from outside

Check from another machine, not the server itself:

```bash
openssl s_client -connect bot.example.com:443 -servername bot.example.com 2>/dev/null | openssl x509 -noout -dates
curl -s "https://api.telegram.org/bot<TOKEN>/getWebhookInfo"
```

The first shows the certificate dates; the second shows what Telegram thinks:
the address, how many updates wait in the queue, and `last_error_message`.
An error about TLS means the certificate, not your code.

## The four failures you will actually meet

| Failure | Symptom | Fix |
| --- | --- | --- |
| Certificate expired | Bot silent while process runs | Renew + reload nginx |
| Self-signed certificate | Telegram never accepts it | Use Let's Encrypt or another trusted CA |
| Port 80 closed | Domain check fails, renewal stops | Open 80 for renewal, or switch to DNS-01 challenge |
| Wrong name | Cert for `www.example.com`, webhook at `example.com` | One certbot run with both names: `-d example.com -d www.example.com` |

## Recovery after an expiry

While the certificate is bad, Telegram cannot deliver updates but **does not
lose them** — they queue. Renew, reload nginx, check `getWebhookInfo`; a minute
later the bot receives everything that piled up, with no code change.

## Checklist

- [ ] Trusted certificate, name matching the address (both apex and www)
- [ ] Port 443 open, port 80 reachable for the HTTP-01 check
- [ ] certbot timer enabled, `certbot renew --dry-run` passes
- [ ] Deploy hook reloads nginx after renewal
- [ ] `getWebhookInfo` clean, queue not growing

## References

- Original article: [HTTPS for a bot webhook: certbot renew and what breaks](https://dev.to/mamalubitlal/https-for-a-bot-webhook-certbot-renew-and-what-breaks-13a3)
- Telegram Bot API manual: [setWebhook / ports](https://core.telegram.org/bots/webhooks)
- Related: [[explanation-ssl-tls-three-jobs]], [[explanation-tls-1-3-handshake-1rtt-0rtt]]

---
title: 'Hardening Docker Compose for Production: Seven Default Behaviours That Bite'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: docker
source: Rozoom News via DEV.to Tech News
source_url: https://dev.to/rozoomnews/docker-production-gotchas-seven-behaviours-that-bite-3gd5
date: 2026-12-20
keywords:
- knowledge-base
- docker
- cloud-infrastructure
- how-to
---
# Hardening Docker Compose for Production: Seven Default Behaviours That Bite

Docker's defaults are tuned for a laptop, where a 19 MB log file and a 10-second stop are free. On a single production box they take servers down. Each behaviour below was reproduced live on Docker 28.3.1 with real command output. Use this as a review checklist for any Compose stack you run or inherit.

## 1. A restart policy does not act on `unhealthy`

`restart: always` reacts only to the main process **exiting**; a healthcheck only **writes a status**. Nothing in plain Docker connects the two (Swarm and Kubernetes do act on health; Compose does not):

```bash
docker run -d --name dw1 --restart always \
  --health-cmd 'exit 1' --health-interval 2s --health-retries 1 \
  alpine:3 sleep 600
sleep 12
docker inspect -f 'status={{ .State.Status }} health={{ .State.Health.Status }} failing={{ .State.Health.FailingStreak }} restarts={{ .RestartCount }}' dw1
# status=running health=unhealthy failing=5 restarts=0
```

A deadlocked app that keeps its port open sits there as `Up 3 days (unhealthy)` forever. Fix: make the process exit when broken; otherwise poll from outside — a systemd timer running `curl -fsS --max-time 5 http://127.0.0.1:3000/health >/dev/null || docker restart app` actually works. Keep healthchecks for what they are genuinely good at: `depends_on: condition: service_healthy`.

## 2. A published port walks straight past ufw

Docker inserts a DNAT rule in the `nat` table and a FORWARD rule that jumps to `DOCKER-USER`/`DOCKER-FORWARD` **before** the first ufw chain — so `ufw status` saying "only 22/80/443" is a lie once you `-p` a port:

```bash
docker run -d --name pub -p 8099:80 nginx:alpine
iptables -t nat -S | grep 8099
# -A DOCKER ! -i docker0 -p tcp -m tcp --dport 8099 -j DNAT --to-destination 172.17.0.5:80
iptables -S FORWARD | head -8
# -A FORWARD -j DOCKER-USER   <-- evaluated before ufw chains
```

`DOCKER-USER` is empty on most boxes (`-N DOCKER-USER`) even though it exists precisely for user rules Docker won't overwrite. Fixes, in order of value:

1. Bind to localhost: `-p 127.0.0.1:8099:80` + SSH tunnel (right default for every admin UI).
2. Don't publish at all — put the container on the reverse proxy's network and reach it by service name.
3. Write rules into `DOCKER-USER`: `iptables -I DOCKER-USER -i eth0 ! -s 203.0.113.0/24 -p tcp --dport 8099 -j DROP`.

## 3. Logs have no rotation until you add it

The `json-file` driver's default config is `{}` — no `max-size`, no `max-file`. One chatty container filled 19 MB in 20 seconds; a debug-logging app over a long weekend is a full root filesystem (DB stops accepting writes, TLS renewal fails). Fix globally in `/etc/docker/daemon.json`, then `systemctl restart docker` (applies to **newly created** containers only — recreate existing ones):

```json
{
  "log-driver": "json-file",
  "log-opts": { "max-size": "10m", "max-file": "3" }
}
```

Per service in Compose:

```yaml
logging:
  driver: json-file
  options:
    max-size: "10m"
    max-file: "3"
```

## 4. PID 1 is a shell, and your SIGTERM goes nowhere

```bash
docker run -d --name dw2 alpine:3 sh -c 'trap "echo caught; exit 0" TERM; sleep 600'
time docker stop dw2   # 10.11s  (trap never fires: shells queue it until foreground cmd ends)
docker run -d --name dw3 --init alpine:3 sleep 600
time docker stop dw3   # 0.09s
```

`docker stop` sends SIGTERM to PID 1, waits the grace period, then SIGKILL. Most of the time that's slow deploys; occasionally it's data loss for your DB/queue consumer. Fixes: exec-form `CMD ["nginx", "-g", "daemon off;"]` (never the string form); `exec` as the last line of entrypoint scripts; `init: true` in Compose. Verify with `docker exec <name> ps -o pid,comm` — check what PID 1 actually is.

## 5. Container DNS only exists on networks you created

Default bridge: the host's `/etc/resolv.conf` is copied in — container names resolve to nothing. On a `docker network create` network (which Compose always makes for you): `nameserver 127.0.0.11`, Docker's embedded DNS that makes `postgres://db:5432` work. This is why `docker run` examples from blog posts can't find each other while the same images in Compose can. Service names are only stable on user-defined networks (legacy `--link` is gone).

## 6. Compose hands you a different subnet than the one you whitelisted

`docker compose down` deletes the project network; the next `up` takes the **next free** block. Two unrelated networks created in between moved `app_default` from `172.19.0.0/16` to `172.21.0.0/16` — silently breaking every `pg_hba.conf` line, firewall rule, or `X-Forwarded-For` CIDR allowlist pinned to the old range. Fix: stop pinning subnets, or pin it in Compose so it can't drift:

```yaml
networks:
  default:
    ipam:
      config:
        - subnet: 172.28.0.0/24
```

## 7. An OOM kill does not look like a crash

```bash
docker run --rm -m 32m alpine:3 sh -c 'a=""; while true; do a="$a$(head -c 1000000 /dev/zero | tr "\0" x)"; done'
echo $?   # 137  (= 128 + 9, SIGKILL: no exception, no stack trace, nothing in docker logs)
```

The kernel killed an ordinary host process (the container's PID 1 appears in the host process table as `NSpid: 1085777 1`). Debug order: `docker inspect -f '{{ .State.ExitCode }} {{ .State.OOMKilled }}'` → `dmesg -T | grep -i oom` → set `mem_limit` on **every** service so the kernel kills the misbehaving container instead of whatever the host valued most.

## The production Compose checklist

```yaml
services:
  app:
    image: app:1.4.2          # not :latest
    init: true                # PID 1 forwards signals
    restart: unless-stopped
    mem_limit: 512m           # the kernel kills this, not your database
    ports:
      - "127.0.0.1:3000:3000" # never a bare host port
    logging:
      driver: json-file
      options:
        max-size: "10m"
        max-file: "3"
    healthcheck:
      test: ["CMD", "wget", "-qO-", "http://localhost:3000/health"]
      interval: 30s
    depends_on:
      db:
        condition: service_healthy

networks:
  default:
    ipam:
      config:
        - subnet: 172.28.0.0/24   # so a redeploy cannot move it
```

Plus two things outside the file: `log-opts` in `/etc/docker/daemon.json` for anything started by hand, and an external watchdog for the health status Docker will not act on.

## References

- Original article: [Docker Production Gotchas: Seven Behaviours That Bite](https://dev.to/rozoomnews/docker-production-gotchas-seven-behaviours-that-bite-3gd5) (originally at [news.rozoom.app](https://news.rozoom.app/self-hosting/docker-production-gotchas/))
- Related background: the "Docker is weird" HN post on containers-not-being-kernel-objects that inspired this companion piece
- Related KB notes: [[explanation-containers-vs-virtual-machines]], [[howto-understand-docker-container-isolation-mechanisms]], [[howto-automate-rollback-and-failure-tolerance-for-updates]]

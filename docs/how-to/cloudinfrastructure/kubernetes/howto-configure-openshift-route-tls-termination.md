---
title: 'Choosing OpenShift Route TLS Termination: edge vs reencrypt vs passthrough
  (and Debugging Router 503s)'
diataxis: How-to Guide
domain: cloud-infrastructure
topic: kubernetes
source: DEV.to Tech News
source_url: https://dev.to/florient_4262fab5463a691/openshift-routes-edge-reencrypt-or-passthrough-choosing-without-breaking-your-tls-termination-2l1p
date: 2026-12-14
keywords:
- knowledge-base
- kubernetes
- cloud-infrastructure
- how-to
---
# Choosing OpenShift Route TLS Termination: edge vs reencrypt vs passthrough (and Debugging Router 503s)

![OpenShift route termination modes](explanation-openshift-route-termination-modes.svg)

A `503 Service Unavailable` served by HAProxy on OpenShift is, nine times out of ten, a mismatch between the Route's **TLS termination mode** and what the pod actually speaks. Routes (`route.openshift.io/v1`) are managed by the Ingress Operator, which runs `IngressController` CRs; each produces HAProxy pods in `openshift-ingress` that watch Routes/Services/Endpoints and regenerate `/var/lib/haproxy/conf/haproxy.config`. Crucially, the router load-balances **directly to pod IPs (endpoints), not the Service ClusterIP** — and vanilla `Ingress` objects are silently converted to Routes.

## Decision table

| Mode | TLS ends at | Router sees HTTP | Pod cert | Path routing | X-Forwarded headers | Cookie stickiness | Use when |
|---|---|---|---|---|---|---|---|
| `edge` | HAProxy (forwards plain HTTP) | yes | wildcard `*.apps.<domain>` ok | yes | yes | yes | SDN-internal traffic acceptable; app cannot do TLS |
| `reencrypt` | HAProxy, then new TLS to pod | yes | service-ca ok | yes | yes | yes | Default choice for anything handling credentials/tokens/PII |
| `passthrough` | the pod (HAProxy is TCP+SNI only) | **no** | **must be valid for public hostname** (service-ca NOT trusted by browsers) | **no** (`spec.path` rejected) | **none** (PROXY protocol instead) | **no** (source-IP hash) | End-to-end TLS the router must not see: mTLS to app, gRPC with client certs, TLS DB protocols |

## Configure each mode

```bash
# edge (default wildcard cert unless you pass --cert/--key)
oc create route edge my-app --service=my-app --port=8080 --hostname=my-app.apps.example.com

# passthrough (pod owns the cert; port is the pod's TLS port)
oc create route passthrough my-app --service=my-app --port=8443 --hostname=my-app.apps.example.com

# reencrypt with explicit destination CA
oc create route reencrypt my-app --service=my-app --port=8443 \
  --hostname=my-app.apps.example.com --dest-ca-cert=service-ca.crt
```

Always set `insecureEdgeTerminationPolicy: Redirect` (302 on port 80 → HTTPS). `Allow` serves plaintext on 80 — avoid; `None` closes port 80 (the only `Allow`-free option on passthrough).

### Zero-renewal reencrypt with the service CA operator

Annotate the Service; the operator creates and **auto-rotates** secret `my-app-tls` (`tls.crt`/`tls.key` valid for `my-app.demo.svc`):

```yaml
apiVersion: v1
kind: Service
metadata:
  name: my-app
  namespace: demo
  annotations:
    service.beta.openshift.io/serving-cert-secret-name: my-app-tls
```

Mount the secret at `/etc/tls/private` in the Deployment, then the Route can **omit `destinationCACertificate`** — the router falls back to the cluster service CA bundle, which signed the cert. Public wildcard at the router + service-ca in the pod + `reencrypt` = encrypted every hop, no manual cert work.

## Headers, stickiness, tuning

- `edge`/`reencrypt` inject `X-Forwarded-For/-Host/-Port/-Proto` and RFC 7239 `Forwarded`. Trust `X-Forwarded-Proto` in the app or you get `http://` links and redirect loops.
- Header policy per Route: `haproxy.router.openshift.io/set-forwarded-headers: append|replace|never|if-none`; per IngressController: `spec.httpHeaders.forwardedHeaderPolicy`. Use `replace` with untrusted clients (spoofing).
- Stickiness: `haproxy.router.openshift.io/cookie_name`, or `disable_cookies: "true"`. Passthrough: `balance: source` — but behind a cloud LB doing SNAT all clients share one source IP and traffic collapses onto one pod.
- Set the TLS profile centrally: `IngressController.spec.tlsSecurityProfile.type: Intermediate`.
- Rate limiting: `haproxy.router.openshift.io/rate-limit-connections` with `.concurrent-tcp` / `.rate-http` sub-keys.
- Route spec stores `tls.key` inline — anyone with `get route` can read it; prefer external Secret references / restrict RBAC.

## Debugging a router 503 — ordered checklist

1. **Endpoints exist?** `oc get endpointslices -n demo -l kubernetes.io/service-name=my-app` — empty means selector mismatch or pods not Ready.
2. **Route admitted?** Check `.status.ingress[*].conditions`; `False`/`HostAlreadyClaimed` = hostname owned by another namespace.
3. **Port correct?** `spec.port.targetPort` refers to the **Service** port (name or number), not the container port — a typo is a silent 503.
4. **Protocol consistent?** edge→HTTPS pod = 503; reencrypt→HTTP pod = 503; reencrypt with wrong/missing destinationCA = 503; passthrough→HTTP pod = browser handshake failure. Bypass the router to isolate:
   ```bash
   oc -n demo run curl --rm -it --image=registry.access.redhat.com/ubi9/ubi-minimal \
     --restart=Never -- curl -vk https://my-app.demo.svc:8443/healthz
   ```
5. **Read the generated HAProxy config** — backend naming reveals the applied mode: `be_edge_http:` (edge), `be_secure:` (reencrypt), `be_tcp:` (passthrough). No `server` lines → back to step 1.
   ```bash
   oc -n openshift-ingress rsh $ROUTER grep -A8 "demo:my-app" /var/lib/haproxy/conf/haproxy.config
   ```
6. **Enable access logs** (`IngressController.spec.logging.access.destination.type: Container`, then `oc logs deploy/router-default -c logs -f`). Termination flags: `SC--` = server connection failed (TLS mismatch / refused), `NI--`/`sH--` = server timeout.

## References

- [OpenShift Routes: edge, reencrypt or passthrough — DEV.to](https://dev.to/florient_4262fab5463a691/openshift-routes-edge-reencrypt-or-passthrough-choosing-without-breaking-your-tls-termination-2l1p)
- Related in KB: Kubernetes-Ingress howto, [Least-privilege sandbox for AI agents on Kubernetes](howto-least-privilege-sandbox-ai-agents-kubernetes.md)

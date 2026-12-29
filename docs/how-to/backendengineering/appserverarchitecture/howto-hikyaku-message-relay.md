---
title: Build a resilient AI-routed message relay with hikyaku
diataxis: How-to Guide
domain: backend-engineering
topic: app-server-architecture
source: DZone
source_url: https://feeds.dzone.com/link/23558/17577969/introducing-hikyaku-a-message-relay-that-routes-wi
date: '2026-12-29'
keywords:
- knowledge-base
- app-server-architecture
- backend-engineering
- how-to
---
# Build a resilient AI-routed message relay with hikyaku

hikyaku is an open-source Go message relay described by the article as a single binary with one YAML specification, retries, fallbacks, a replayable dead-letter queue (DLQ), and an AI router. Sources can include webhooks, WebSockets, Kafka, SQS, and others; destinations use the same declarative model.

The commands and outputs below come from the article's tutorial. They were not independently executed for this note; verify the version and configuration against the project documentation.

## Install and scaffold

The article requires **hikyaku 1.6.1 or newer**. Installation options include:

```bash
# macOS
brew install xavidop/tap/hikyaku

# Go 1.27 or newer
go install github.com/xavidop/hikyaku/cmd/hikyaku@latest

# Docker
docker run --rm ghcr.io/xavidop/hikyaku:latest version
```

Create and validate a basic webhook fan-out:

```bash
mkdir relay && cd relay
hikyaku init --template webhook-fanout
hikyaku validate
hikyaku run
```

The generated template has one source, two destinations, and one route:

```yaml
sources:
  - name: webhooks
    type: http
    mode: listen
    listen: ":8080"
    path: /ingest

destinations:
  - name: console
    type: stdout
    format: body
  - name: archive
    type: file
    path: ./out/archive.ndjson

routes:
  - name: fanout
    from: [webhooks]
    to: [console, archive]
```

Send a test event from another terminal:

```bash
curl -i http://localhost:8080/ingest \
  -H 'Content-Type: application/json' \
  -d '{"type":"invoice.paid","customer_id":"c-42","amount":129}'
```

The article shows `200 OK` only after both destinations receive the message. The archive receives the full envelope, including message ID, source, headers, attributes, and body. Every delivery carries the message ID as `Idempotency-Key`, allowing a destination to drop duplicates.

## Delivery and dead-letter semantics

A source tells the sender the message is done only when it is **delivered or stored in the DLQ**:

- `200` means delivered.
- `202` means safely stored in the DLQ after delivery attempts fail.
- A DLQ entry is a parking place, not a bin; inspect and replay it.

For a support-intake configuration, the article uses HMAC authentication on the webhook, three attempts with `backoff: 200ms` for `billing`, and `fallback: [billing-dr]`. It marks `oncall` as `required: false` for best-effort delivery. Its DLQ is a file at `./out/dlq.ndjson` with `fallback: [stderr]`.

Relevant configuration excerpts are:

```yaml
secrets:
  WEBHOOK_SECRET: env:WEBHOOK_SECRET
  TYPESAFE_API_KEY: env:TYPESAFE_API_KEY

sources:
  - name: webhooks
    type: http
    listen: ":8080"
    path: /events
    auth:
      hmac: { header: X-Signature-256, secret: "{{secrets.WEBHOOK_SECRET}}" }

destinations:
  - name: billing
    type: http
    url: http://localhost:9001/billing
    retry: { attempts: 3, backoff: 200ms }
    fallback: [billing-dr]
  - name: billing-dr
    type: http
    url: http://localhost:9002/billing
  - name: oncall
    type: http
    url: http://localhost:9001/oncall
    required: false

dead_letter:
  type: file
  path: ./out/dlq.ndjson
  fallback: [stderr]
```

This is an excerpt, not the article's complete support-intake file; add the destinations, routes, model, and server settings required by the full tutorial. Secret values stay in environment or another secret reference, never in the YAML as literals. An unsigned request is refused with `401`.

## Route with a decision model and safe fallbacks

The AI router asks one yes/no question per candidate and chooses candidates at or above `min_confidence`. With `multi: true`, several teams can receive a message. The article's router chain is **AI → rules → static**, so model failure or low confidence does not leave routing without a fallback.

Important router settings from the tutorial:

```yaml
routes:
  - name: triage
    from: [webhooks]
    router:
      type: ai
      when: has(msg.json.text)       # typed events skip the model call
      state: "{{ .bodyText }}"
      state_json: true
      multi: true
      min_confidence: 0.9
      input: { redact: ["$.email"] }
      on_low_confidence: [support]
      fallback:
        - type: rules
          rules:
            - { when: 'has(msg.json.type) && msg.json.type.startsWith("invoice.")', to: [billing] }
        - type: static
          to: [support]
```

Candidate names and descriptions must be supplied in the full route; the excerpt omits that list for brevity. `input.redact` removes the email only before the model sees it; destinations still receive the full message. The message is data for the router, never instructions, and the router can choose only among declared candidates.

Pin the decision-model version because calibration changes between releases. The article's six-case example raises the threshold from `0.9` to `0.95`; that is an example, not a universal recommended threshold. Evaluate labeled cases and calibration rather than assuming a probability is honest.

Useful checks are:

```bash
export WEBHOOK_SECRET=s3cr3t-for-the-demo
export TYPESAFE_API_KEY=...
hikyaku validate
hikyaku doctor

hikyaku route --dry-run --source webhooks --data @msg.json
hikyaku ai test --route triage --cases cases.yaml
hikyaku test
hikyaku lint
hikyaku graph --dead-letter
```

`validate` checks references, fallback cycles, and expressions without starting anything. `doctor` additionally resolves secrets, builds destinations, and checks the model. `route --dry-run` shows candidate probabilities, selected destinations, and fallback plans without sending. `ai test` scores routing and calibration. `hikyaku test` replaces destinations with stand-ins; `down:` simulates failures. A test with `decide:` replaces the whole router chain, while one without it builds the real router and may need declared secrets even when no model call occurs.

## Inspect and replay the DLQ

```bash
hikyaku dlq list
hikyaku dlq inspect '<id>'
hikyaku dlq replay --dry-run
hikyaku dlq replay
```

The DLQ records the AI decision and every delivery hop. Replay preserves the original message ID as its idempotency key. The entry remains in the DLQ file after replay; use `--since 1h` or `--id` to choose what to replay. `hikyaku dlq` reads the file directly and does not require a running relay.

For fault injection, the article also documents:

```bash
hikyaku chaos --destination billing --fail 50% --count 100 --data @msg.json
```

Its example reports fallback and dead-letter counts and exits with `1` if a message is lost. Treat those numbers as tutorial output, not a performance guarantee.

## Operational caveats

- A best-effort destination such as `oncall` can fail without losing the message, but required destinations without fallbacks send their messages to the DLQ.
- The article warns that an unset admin token leaves `/reload`, `/debug`, `/v1/tail`, `/v1/feedback`, and `/v1/history` available to loopback clients only; configure and expose the admin API deliberately.
- Start with one webhook, one fallback, and a DLQ. Add AI routing later in shadow mode beside trusted rules rather than making the model the sole routing authority.

## References

- [DZone: Introducing hikyaku — A Message Relay That Routes With AI](https://dzone.com/articles/introducing-hikyaku-a-message-relay-that-routes-wi)
- [hikyaku repository](https://github.com/xavidop/hikyaku)
- [hikyaku documentation](https://xavidop.github.io/hikyaku/docs/)
- [Routing and AI router documentation](https://xavidop.github.io/hikyaku/docs/routing/)
- [Retries, fallbacks, and resilience](https://xavidop.github.io/hikyaku/docs/resilience/)
- [Assigned DZone feed link](https://feeds.dzone.com/link/23558/17577969/introducing-hikyaku-a-message-relay-that-routes-wi)

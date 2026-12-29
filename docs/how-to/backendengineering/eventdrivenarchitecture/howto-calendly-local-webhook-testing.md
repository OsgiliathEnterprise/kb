---
title: Test Calendly Webhooks Locally with a Stable Public URL
diataxis: How-to Guide
domain: backend-engineering
topic: event-driven-architecture
source: DEV.to Tech News
source_url: https://dev.to/instatunnel/calendly-wont-let-you-change-a-webhook-url-set-up-local-testing-once-2lmp
date: '2026-12-29'
keywords:
- knowledge-base
- event-driven-architecture
- backend-engineering
- how-to
---
# Test Calendly Webhooks Locally with a Stable Public URL

![Calendly local webhook testing path](howto-calendly-local-webhook-testing.svg)

Calendly's API can create, read, list, and delete webhook subscriptions, but cannot update an existing subscription's callback URL. The URL must include a scheme and resolve to a public address; `localhost` is rejected. A duplicate URL for the same user in one organization returns `409`. Only `2xx` is success, redirects count as failures, and the connection/read timeouts are 10 and 15 seconds. Most importantly, **returning `410 Gone` deletes the subscription immediately with no retry**. Other failures are retried with exponential backoff for up to 24 hours and can then disable the subscription.

The create request field is `url`; the response field is `callback_url`. A disabled subscription still exists and occupies its URL, so delete it before creating a replacement on that URL. A deleted subscription is gone. Signing keys are write-only and cannot be retrieved from the API.

## 1. Use a stable public tunnel

The walkthrough uses InstaTunnel and local port 3000:

```bash
npm install -g instatunnel

# New users: starts a verification email flow
instatunnel auth login -e you@example.com

# Save your API key
instatunnel auth set-key "it_your_api_key"

instatunnel 3000 --subdomain yourname-calendly-dev
```

The callback URL is:

```text
https://yourname-calendly-dev.instatunnel.my/webhooks/calendly
```

A free InstaTunnel session lasts 24 hours. Restart with the same `--subdomain` value; free names are first come, first served and are not reserved. ngrok's free assigned dev domain and a Cloudflare named tunnel can also remain stable. Cloudflare Quick Tunnel gets a different random hostname each time, so it is not suitable for a permanent Calendly callback. A changed tunnel hostname requires deleting and recreating the subscription.

Treat the tunnel name as security-sensitive: its holder can receive invitee names and email addresses and can answer `410` to delete the subscription. Choose a hard-to-guess name, delete the subscription when finished, and use a reserved name or your own domain for long-lived use.

## 2. Verify signatures against the raw body

Calendly sends `Calendly-Webhook-Signature: t=<unix-timestamp>,v1=<hex-hmac>`. The signature is HMAC-SHA256 of `"<t>." + raw_body`, hex encoded. Hash the raw bytes exactly as received; parsing and re-serializing JSON can change accented names, escaped characters, decimals, or large numbers.

Save this Node.js standard-library receiver as `server.mjs`:

```javascript
import { createServer } from "node:http";
import { createHmac, timingSafeEqual } from "node:crypto";
import { appendFileSync } from "node:fs";

// Comma-separated, so you can accept a tester key or a rotating key
const KEYS = (process.env.CALENDLY_SIGNING_KEYS ?? "")
  .split(",").map((k) => k.trim()).filter(Boolean);

function verify(header, body, tolerance = 180) {
  const parts = Object.fromEntries(
    header.split(",").map((p) => p.trim().split("=", 2)),
  );
  const { t, v1 } = parts;
  if (!v1 || !/^\d+$/.test(t ?? "")) return false;
  if (Math.abs(Date.now() / 1000 - Number(t)) > tolerance) return false;

  const received = Buffer.from(v1);
  return KEYS.some((key) => {
    const expected = Buffer.from(
      createHmac("sha256", key).update(`${t}.`).update(body).digest("hex"),
    );
    return expected.length === received.length &&
      timingSafeEqual(expected, received);
  });
}

createServer((req, res) => {
  const [pathname] = req.url.split("?");
  if (req.method !== "POST" || pathname !== "/webhooks/calendly") {
    return res.writeHead(404).end();
  }

  const chunks = [];
  let size = 0;
  req.on("data", (chunk) => {
    size += chunk.length;
    if (size > 1_000_000) return req.destroy();
    chunks.push(chunk);
  });

  req.on("end", () => {
    const body = Buffer.concat(chunks);
    const header = req.headers["calendly-webhook-signature"] ?? "";
    if (!verify(header, body)) return res.writeHead(401).end();

    try {
      const { event, payload } = JSON.parse(body);
      appendFileSync("deliveries.ndjson", body.toString("utf8") + "\n");
      console.log(event, payload?.uri);
      res.writeHead(200).end();
    } catch (err) {
      console.error(err);
      res.writeHead(500).end(); // retried by Calendly; never 410
    }
  });
}).listen(3000, () => console.log("Listening on :3000"));
```

Generate a signing key and start the receiver (the `--env-file` flag requires Node 20.6 or later):

```bash
echo "CALENDLY_SIGNING_KEYS=$(openssl rand -hex 32)" > .env
node --env-file=.env server.mjs
```

Keep `.env` and `deliveries.ndjson` out of Git; the log contains personal data. The 180-second timestamp window limits replay and matches Calendly's sample code; check the machine clock if valid requests fail. In production, acknowledge quickly and put slow work in a queue.

## 3. Test the endpoint before subscribing

Use the endpoint tester on Calendly's **Webhooks** tab in Developer tools. It sends a signed sample event without a token or booking. Copy the test signing key into `CALENDLY_SIGNING_KEYS` after a comma with no spaces, restart the server, enter the public HTTPS callback URL, choose an event, and click **Send signed test event**. A `200` checks the tunnel, route, and signature code; `401` usually means the signature check failed. The tester allows up to 50 test events per minute. A `410` there deletes nothing because no subscription exists. Remove the test key afterward; real deliveries are not signed with it.

## 4. Create the subscription

Use a personal access token with `webhooks:write` (which includes `webhooks:read`), `scheduled_events:read`, and `users:read`. Calendly shows the token only once. The article's bash/curl/jq example is:

```bash
export CALENDLY_TOKEN="your-token"
export CALLBACK="https://yourname-calendly-dev.instatunnel.my/webhooks/calendly"
set -a; source .env; set +a

ME=$(curl -s https://api.calendly.com/users/me \
  -H "Authorization: Bearer $CALENDLY_TOKEN")
export USER_URI=$(echo "$ME" | jq -r .resource.uri)
export ORG_URI=$(echo "$ME" | jq -r .resource.current_organization)

curl -s -X POST https://api.calendly.com/webhook_subscriptions \
  -H "Authorization: Bearer $CALENDLY_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{
    \"url\": \"$CALLBACK\",
    \"events\": [\"invitee.created\", \"invitee.canceled\"],
    \"organization\": \"$ORG_URI\",
    \"user\": \"$USER_URI\",
    \"scope\": \"user\",
    \"signing_key\": \"${CALENDLY_SIGNING_KEYS%%,*}\"
  }" | jq
```

Save the response's `resource.uri` as `SUBSCRIPTION_URI`; it is needed to inspect or delete the subscription. Put every needed event on one subscription because a second subscription cannot share the same URL for the same user. `user` scope is for solo development; `organization` scope needs an admin or owner and receives the organization's matching events. Always set a signing key with a personal access token; without one, deliveries are unsigned.

The endpoint tester does not test the subscription. A real booking or `POST /invitees` (requiring `scheduled_events:write`) fires a real `invitee.created`; calendar invites and workflows run as usual, so use an address you own. Free and trial accounts are limited to 5 bookings per user per day. To test without a booking, include `event_type.updated` and update an event type with `PATCH /event_types/{uuid}`; that needs `event_types:read` and `event_types:write`, and payloads can include host-only fields such as `internal_note`.

## 5. Monitor failures and recover deliberately

Check the saved subscription URI:

```bash
curl -s "$SUBSCRIPTION_URI" -H "Authorization: Bearer $CALENDLY_TOKEN" \
  | jq '.resource | {state, retry_started_at}'
```

`state` shows whether it is disabled; non-null `retry_started_at` means deliveries are failing while the 24-hour window is still running. A successful delivery resets the retry clock. If failures continue for 24 hours, the next failed attempt disables the subscription.

Calendly can deliver the same event more than once and in any order, and there is no delivery ID. For invitee events, deduplicate with `payload.uri` plus `event`; a reschedule creates a new invitee with a new URI. After a real `410`, there is no retry window and nothing to re-enable. List subscriptions, remove the cause of any `410`, recreate the subscription (possibly with a new URI), and backfill by querying current API state rather than expecting replay. The article's backfill example filters meetings by start time and reconciles invitee `updated_at`; it is a list to reconcile, not a replay, and other event families need separate reconciliation.

To rotate a personal-access-token subscription's key, briefly run two subscriptions on different callback URLs, put the new key first in `CALENDLY_SIGNING_KEYS`, then delete the old subscription and remove the old key. An OAuth app has one signing key for all its subscriptions and cannot rotate that key this way.

## References

- [DEV.to: Calendly Won’t Let You Change a Webhook URL — local testing](https://dev.to/instatunnel/calendly-wont-let-you-change-a-webhook-url-set-up-local-testing-once-2lmp)
- [Calendly webhooks guide](https://developer.calendly.com/docs/webhooks/overview)
- [Calendly: Create Webhook Subscription](https://developer.calendly.com/api-docs/calendly-api/webhooks/create-webhook-subscription)
- [Calendly: List Webhook Subscriptions](https://developer.calendly.com/api-docs/calendly-api/webhooks/list-webhook-subscriptions)
- [Calendly personal access tokens](https://developer.calendly.com/docs/authentication/how-to-authenticate-with-personal-access-tokens)
- [Calendly authorization scopes](https://developer.calendly.com/docs/authentication/scopes)
- [Calendly: Create Event Invitee](https://developer.calendly.com/api-docs/calendly-api/scheduled-events/create-event-invitee)
- [Calendly: List Events](https://developer.calendly.com/api-docs/calendly-api/scheduled-events/list-scheduled-events)
- [Calendly: List Event Invitees](https://developer.calendly.com/api-docs/calendly-api/scheduled-events/list-event-invitees)
- [Calendly API rate limits](https://developer.calendly.com/api-docs/overview/rate-limits)
- [InstaTunnel CLI package](https://www.npmjs.com/package/instatunnel)
- [InstaTunnel pricing](https://instatunnel.my/pricing)
- [ngrok free plan limits](https://ngrok.com/docs/pricing-limits/free-plan-limits)
- [Cloudflare tunnel concepts](https://developers.cloudflare.com/tunnel/concepts/)
- [Cloudflare named tunnels](https://developers.cloudflare.com/tunnel/get-started/)

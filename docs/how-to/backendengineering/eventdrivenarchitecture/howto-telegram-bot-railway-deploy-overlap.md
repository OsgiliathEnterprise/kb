---
title: 'How to Make a Telegram Bot Safe Across Rolling Deploys (Railway Overlap: Redis
  Claim, External Routing, SIGTERM Drain, Webhooks)'
diataxis: How-to Guide
domain: backend-engineering
topic: event-driven-architecture
source: DEV.to Tech News
source_url: https://dev.to/najmulhasan-dev/telegram-bot-on-railway-fixing-duplicate-and-misrouted-updates-during-deploys-1j0f
date: '2026-12-07'
keywords:
- knowledge-base
- event-driven-architecture
- backend-engineering
- how-to
---
# How to Make a Telegram Bot Safe Across Rolling Deploys

A zero-downtime platform (Railway, and anything with the same model) starts the new deployment **before** stopping the old one. For an HTTP API that overlap window is harmless; for a **bot that pulls its own work** it is not, because for a few seconds two copies of the bot are alive and both are talking to Telegram. The failure signatures:

1. **Long-polling fights.** Telegram allows one `getUpdates` consumer per bot token. The loser gets `409 Conflict: terminated by other getUpdates request; make sure that only one bot instance is running`, and the two processes alternate winners.
2. **Split routing state.** A chat→thread routing table in a module-level `Map` exists once per process; an update handled by the new process cannot see the conversation the old process just opened, so the reply goes to the wrong thread or opens a duplicate one.
3. **Double handling.** An update started but not finished by one process is redelivered to the other.

None of it reproduces locally, where you run one process.

Two Railway variables govern the handover — `RAILWAY_DEPLOYMENT_OVERLAP_SECONDS` (how long the old deployment lives after the new is active, default `0`) and `RAILWAY_DEPLOYMENT_DRAINING_SECONDS` (SIGTERM→SIGKILL grace, default `0`) — but even with both at zero the new container boots and connects to Redis/MongoDB before the old one gets `SIGTERM`. So **assume two instances always**.

## Fix 1 — Claim every `update_id` in Redis before doing any work

Telegram guarantees `update_id` uniqueness **per bot**, so include the bot id in the key (essential on multi-tenant platforms where each tenant has its own bot). `SET ... NX` is atomic, so exactly one process wins:

```js
// middleware/dedupe.js
export function dedupeUpdates(redis, ttlSeconds = 86400) {
  return async (ctx, next) => {
    const key = `tg:update:${ctx.botInfo.id}:${ctx.update.update_id}`;
    const claimed = await redis.set(key, "1", "EX", ttlSeconds, "NX");
    if (claimed !== "OK") return; // another instance already has it
    return next();
  };
}

// bot.js
import { Telegraf } from "telegraf";
import Redis from "ioredis";
import { dedupeUpdates } from "./middleware/dedupe.js";

const redis = new Redis(process.env.REDIS_URL);
const bot = new Telegraf(process.env.BOT_TOKEN);

bot.use(dedupeUpdates(redis)); // register before every other handler
```

## Fix 2 — Keep routing state out of process memory

Anything that must survive a deploy or be visible to both instances goes to Redis/the database, never a module-level `Map`:

```js
// routing.js
const key = (botId) => `route:${botId}`;

export async function setRoute(redis, botId, customerChatId, threadId) {
  await redis.hset(key(botId), String(customerChatId), String(threadId));
}

export async function getRoute(redis, botId, customerChatId) {
  const threadId = await redis.hget(key(botId), String(customerChatId));
  return threadId === null ? null : Number(threadId);
}
```

In-memory caches stay fine for data that is safe to rebuild (tenant config loaded at boot). The rule: **if losing it — or holding two divergent copies of it — changes where a message goes, it does not live in memory.**

## Fix 3 — Stop cleanly on SIGTERM and give in-flight work a drain window

Without a handler, the old bot keeps polling and handling until SIGKILL. Telegraf's documented shutdown pattern, plus closing Redis:

```js
const shutdown = async (signal) => {
  bot.stop(signal);
  await redis.quit();
};

process.once("SIGINT", () => shutdown("SIGINT"));
process.once("SIGTERM", () => shutdown("SIGTERM"));
```

Then set a drain window as a **service variable** in Railway's Variables tab (not `railway.json` — Railway has deprecated Config-as-Code in favour of Infrastructure-as-Code, and legacy config files only keep working until 2027-01-01):

```
RAILWAY_DEPLOYMENT_DRAINING_SECONDS=15
```

## Fix 4 — Prefer webhooks in production

With long polling both instances compete for one update queue. With a webhook, Telegram pushes each update as an HTTP request and the platform router delivers it to a **single** deployment — no `409` fight. Telegraf can host the webhook server itself:

```js
bot.launch({
  webhook: {
    domain: process.env.RAILWAY_PUBLIC_DOMAIN,
    port: Number(process.env.PORT),
    secretToken: process.env.TG_WEBHOOK_SECRET,
  },
});
```

- `RAILWAY_PUBLIC_DOMAIN` is only set once the service has a public domain — generate one first.
- `secretToken` makes Telegram send `X-Telegram-Bot-Api-Secret-Token`, so non-Telegram requests are rejected.
- **Keep the dedupe middleware anyway:** Telegram repeats any webhook delivery that does not get a `2xx`, and the retry can land on the other instance.
- Switching is **one-way per token**: `getUpdates` stops working while a webhook is set, so a local dev copy polling with the production token will fail — use a separate bot token for development.
- Staying on polling is fine for a single small bot: keep **one replica** and rely on Fixes 1–3 to carry you through deploys.

## Verify your own bot

- Search logs around each deploy for `409 Conflict`. Any hit means two pollers overlapped.
- `grep -rn "new Map(" src/` — for every hit, ask what happens when two processes hold different copies.
- Deploy **while** sending messages from a test account: every message must be answered exactly once, in the right thread.

## Deploy-overlap failure and fixes (diagram)

![Rolling deploy overlap: two bot instances, 409 poller fight, split Map state, and the four fixes](telegram-railway-deploy-overlap.svg)

## References

- **DEV.to post (Telegram Bot on Railway: duplicate and misrouted updates during deploys):** [https://dev.to/najmulhasan-dev/telegram-bot-on-railway-fixing-duplicate-and-misrouted-updates-during-deploys-1j0f](https://dev.to/najmulhasan-dev/telegram-bot-on-railway-fixing-duplicate-and-misrouted-updates-during-deploys-1j0f)
- **Author's original post:** [https://najmulhasan.dev/blog/telegram-bot-railway-deploy-overlap](https://najmulhasan.dev/blog/telegram-bot-railway-deploy-overlap)
- Related in KB: [[howto-idempotent-webhook-handlers-nodejs]], [[howto-idempotent-job-queue-consumers-at-least-once]]

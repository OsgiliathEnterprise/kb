---
title: Migrating from Wrangler to the Cloudflare CLI (cf) 1.0
diataxis: How-to Guide
domain: cloud-infrastructure
topic: edge-compute
source: HackerNews
source_url: https://developers.cloudflare.com/changelog/post/2026-12-08-general-availability/
date: 2026-12-09
keywords:
- knowledge-base
- edge-compute
- cloud-infrastructure
- how-to
---
# Migrating from Wrangler to the Cloudflare CLI (cf) 1.0

Cloudflare CLI (`cf`) reached **1.0 GA on 2026-12-08** and is now the recommended default CLI for all Cloudflare projects. It ships **2,900+ commands generated directly from the Cloudflare API schema**, designed to be equally usable by humans and coding agents. This note is the practical migration path plus the gotchas.

## Install

```bash
npm install --global cf@latest     # or: yarn global add cf@latest / pnpm add --global cf@latest
cf self-update                      # if you had a recent release candidate
```

## Design decisions worth knowing

- **Structured output contract:** every API command writes JSON to stdout and sends prompts/progress/pagination metadata to stderr — pipelines like `cf zones list | jq -r '.[].name'` work, and agents parse without scraping prose.
- **`--dry-run` on every API command** previews the request before sending.
- **Self-discovery without login:** `cf cli search "create a DNS record"` (finds the command locally), `cf schema dns records create` (exact API path/params/body), `cf docs search "proxy a DNS record"` (live docs from the terminal).

## Replace wrangler config with typed `cloudflare.config.ts`

The biggest repository change: `wrangler.jsonc`/`wrangler.toml` → `cloudflare.config.ts` — real TypeScript (imports, helpers, env vars, async values), type-checked in editors **and** through a coding agent's language server, with binding types inferred:

```ts
import { bindings, defineConfig } from "cf/config";
import * as entrypoint from "./src/index.ts" with { type: "cf-worker" };

export default defineConfig(({ mode, isPreview }) => {
  const isStaging = mode === "staging";
  return {
    worker: {
      name: isStaging ? "api-staging" : "api",
      entrypoint,
      compatibilityDate: "2026-12-08",
      // Inferred in the Worker as env.DB: D1Database, env.LOG_LEVEL: "debug" | "info"
      env: {
        DB: bindings.d1({ id: isStaging ? "<STAGING_DB_ID>" : "<PROD_DB_ID>" }),
        LOG_LEVEL: bindings.text(isPreview ? "debug" : "info"),
      },
    },
  };
});
```

Modes (`mode`, `isPreview`) replace duplicated `env` blocks for staging/production/preview.

## Migrate an existing project

```bash
cf migrate --dry-run   # preview
cf migrate             # converts wrangler config, keeps worker name/bindings/IDs/routes/triggers
```

`cf migrate` runs framework setup when detected and lists remaining manual steps as TODO comments in `cloudflare.config.ts`. Official agent prompt pattern: dry-run → migrate → resolve TODOs → update `package.json` scripts / CI that call `wrangler dev|deploy|types` → verify with `cf build && cf deploy --dry-run`.

## Build once, deploy anywhere (CI pattern)

`cf build` writes a standardized artifact to `.cloudflare/output/v1/` (Build Output v1); `cf deploy`, `cf previews deploy`, `cf workers versions create`, `cf workers triggers deploy` consume it with `--prebuilt` — CI builds once and deploys the exact same bytes:

```bash
cf init my-worker && cd my-worker && cf dev   # scaffolds with Vite+ (Vite 8 + Rolldown bundler)
cf build
cf deploy --prebuilt --dry-run
cf deploy --prebuilt
```

New projects use the Cloudflare Vite plugin 2.0 (Vite 8 / Rolldown, 10–30× faster than Rollup, HMR, automatic type generation); Workers that don't use Vite still build with esbuild, so nothing breaks on day one.

## Breaking changes vs 1.0.0-rc (upgrade checklist)

- `cf deploy` family **fails if `CLOUDFLARE_ACCOUNT_ID` ≠ `accountId` recorded in Build Output** (account mismatch protection).
- `cf migrate` config path is now `--wrangler-config <PATH>` (was positional); `--bundler`/`--no-install` removed.
- `cf init workers` removed → use `cf init`; `cf update` renamed `cf self-update`.
- `cf o11y telemetry live-tail|heartbeat` removed → `cf observability tail`.
- Renamed API commands without aliases: `cf dns records batch` → `bulk-apply`, `cf hyperdrive update` → `edit`, `cf organizations members batch create` → `bulk-create --organization-id <ID>`.

## Useful new commands

`cf complete <SHELL> --install` (static completions), `cf durable-objects export` (dump a DO's SQLite DB without waking it), `cf d1 insights recommendations`, `cf d1 migrations apply --local` (splits large SQL into atomic batches), `cf feedback send`. `cf auth login` names invalid OAuth scopes and auto-restarts login on scope change. Agent detection covers Copilot CLI, Antigravity, Kiro, Junie, Goose, Cline, and anything setting `AI_AGENT`.

## References

- **Cloudflare CLI (cf) 1.0 is now generally available** (developers.cloudflare.com changelog, 2026-12-08): [https://developers.cloudflare.com/changelog/post/2026-12-08-general-availability/](https://developers.cloudflare.com/changelog/post/2026-12-08-general-availability/)
- **Migrate a Wrangler project**: [https://developers.cloudflare.com/cf/wrangler/migrate/](https://developers.cloudflare.com/cf/wrangler/migrate/)
- **cf CLI docs**: [https://developers.cloudflare.com/cf/](https://developers.cloudflare.com/cf/)
- Related in this KB: `tutorial-cloudflare-developer-learning-terraform-30-day.md`, `explanation-netlify-edge-functions-firecracker-microvms.md`

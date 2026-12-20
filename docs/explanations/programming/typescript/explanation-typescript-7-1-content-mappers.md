---
title: 'TypeScript 7.1 Content Mappers: First-Party Compiler Plugin System'
diataxis: Explanation
domain: programming
topic: typescript
source: Colin McDonnell (colinhacks.com) via HackerNews
source_url: https://colinhacks.com/essays/typescript-content-mappers
date: 2026-12-20
keywords:
- knowledge-base
- typescript
- programming
- explanations
---
# TypeScript 7.1 Content Mappers: First-Party Compiler Plugin System

TypeScript 7.1 ships **Content Mappers**, a true first-party plugin system built into the (Go) compiler: `tsc` and the editor can now understand imports of *any* file extension (`.sql`, `.toml`, `.vue`, `.graphql`, `.env`, …) without codegen watchers, wrapper CLIs, or LSP hacks. This note explains the mechanism, why a decade of workarounds existed, and the operational caveats. Diagram: ![Content Mappers JSON-RPC flow](explanation-typescript-7-1-content-mappers.svg)

## The problem Content Mappers solve

For TypeScript's whole life the compiler only knew `.ts`/`.js`/`.json` (plus module-variant and `.d.ts` spellings). Real apps import `.vue`, `.svelte`, `.astro`, `.mdx`, `.css`, `.sql`, `.graphql`, `.toml`, `.yaml`, `.env`. The ecosystem built three workaround families:

1. **Codegen watchers** — `graphql-codegen`, `prisma generate`, `sqlc`, `typed-css-modules`: a daemon writes `.ts`/`.d.ts` files to disk on every edit; you inherit stale outputs, merge conflicts, CI drift.
2. **Wrapper compilers** — `vue-tsc`, `svelte-check`, `astro check`: monkey-patch `tsc` in memory and ship a parallel CLI + editor plugin. When TypeScript 7 moved to Go, JS monkey-patching stopped working entirely.
3. **Rewriting everything in TypeScript** — tagged templates, query builders, ORM DSLs, typed `.env` schemas: dragging other formats into `.ts` just to keep type checking.

The older [TypeScript Language Service Plugin API](https://github.com/microsoft/TypeScript/wiki/Writing-a-Language-Service-Plugin) targets LSPs only and never saw broad adoption.

## How Content Mappers work

Both `tsc` and the editor talk to an **external executable over JSON-RPC on stdio**. Two config files wire it up:

`tsconfig.json`:

```json
{
  "compilerOptions": { /* ... */ },
  "contentMappers": [
    { "package": "reylo" },
    { "package": "css-modules-content-mapper" }
  ]
}
```

The mapper package declares its launch command and file extensions in `package.json`:

```json
{
  "typescript": {
    "contentMapper": {
      "exec": ["node", "src/mapper.js"],
      "extensions": [".sql", ".reylo.yaml", ".reylo.yml"]
    }
  }
}
```

When `tsc` sees an import for a registered extension it sends the file contents to the mapper process and receives back a **virtual TypeScript module** — no `.d.ts` files on disk, no background watcher. Editing `get_author.sql` or `config.toml` immediately updates types in every importing `.ts` file.

A mapper can also return two extras that make editing feel native:

- **Diagnostics** — syntax or domain errors from the source file (a bad column in `.sql`, a malformed `.csv` row) surface as normal `tsc` errors at the right line/column, in both editor and CLI output.
- **Span mappings** — tie ranges in the virtual TypeScript back to positions in the original file, so hover, go-to-definition, and rename work *inside* non-TS files. This is what frameworks like Vue previously needed a dedicated language server (Volar) plus a wrapper CLI (`vue-tsc`) to achieve.

Because mappers execute external code:

- CLI runs require an explicit flag: `tsc --noEmit --runExternalCode`
- VS Code gates mappers behind workspace trust.
- The mapper does **not** have to be JavaScript — the protocol is plain JSON-RPC over stdio, so a mapper can shell out to Rust or Go, or even talk to a live database.

**Runtime caveat:** Content Mappers only handle *type checking* (`tsc` and the editor). TypeScript will not emit JS for mapped files, so you still pair them with a bundler plugin (Vite, webpack, Next.js) or a Node `--import` loader.

## Worked example: type-safe SQL imports (Reylo)

`get_author.sql`:

```sql
select u.id, u.name, count(p.id)::int as post_count
from users u
left join posts p on p.user_id = u.id
where u.id = :id::int
group by u.id
```

`main.ts` (with `postgres.js` as client):

```ts
import postgres from "postgres";
import getAuthor from "./get_author.sql";

const db = postgres(process.env.DATABASE_URL!);
const author = await getAuthor.run(db, { id: 1 });
//    ^? { id: number; name: string; post_count: number } | null
```

`getAuthor` comes back typed as a `Query<Vars, Row, "maybeOne", "postgres">` object whose `.run()` returns the inferred row type — because the mapper parsed the SQL and matched it against the live schema. GraphQL works the same way: every operation/fragment becomes a named export checked against the schema, with errors reported on the `.graphql` file itself instead of via a codegen watcher.

## Ecosystem already shipped

Mappers tracked in [awesome-content-mappers](https://github.com/colinhacks/awesome-content-mappers) include: Motherload (TOML/YAML/JSONC/CSV/Markdown frontmatter/`.env`), `@sanity-labs/groq-content-mapper` (GROQ vs Sanity schema), `proto-mapper` (protobuf as gRPC clients), `json-schema-content-mapper`, `interstage` (WGSL shaders as TypeGPU modules), `ts-polyglot` (functions from C/C++/Rust via Node-API), `Workman` (a standalone language), `prompt-content-mapper` (typed Mustache prompts), `content-mapper-auto` (Claude implements a module described in English). Starter template: [content-mapper-starter](https://github.com/colinhacks/content-mapper-starter).

## Why it matters

The TypeScript team introduced the mechanism so frontend frameworks (Vue, Svelte, Astro, Ember, MDX) could support the Go compiler without parallel `*-tsc` wrappers. The generalization is the bigger story: with coding agents, teams invent custom DSLs, template formats, and query languages on weekends — Content Mappers remove the "integrate with tsc and VS Code" wall that used to be the hardest part of shipping any new file format.

## References

- Original essay: [TypeScript's new Content Mapper API is a big deal](https://colinhacks.com/essays/typescript-content-mappers)
- Official announcement: [Announcing TypeScript 7.1](https://devblogs.microsoft.com/typescript/announcing-typescript-7-1/)
- Compiler PR: [microsoft/typescript-go#4712](https://github.com/microsoft/typescript-go/pull/4712)
- Community mapper list: [awesome-content-mappers](https://github.com/colinhacks/awesome-content-mappers)

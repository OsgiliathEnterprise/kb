---
title: Routing Support Tickets with a $0.04/M-Token Decision Model in Snowflake
diataxis: How-to Guide
domain: data-engineering
topic: Snowflake
source: DEV.to Tech News
source_url: https://dev.to/takimiko_gohan/routing-japanese-support-tickets-with-a-004m-token-model-in-snowflake-ha8
date: 2026-11-30
keywords:
- knowledge-base
- Snowflake
- data-engineering
- how-to
---
# Routing Support Tickets with a Cheap Decision Model in Snowflake

Letting an AI agent answer every support ticket is expensive and risky — refund requests and suspicious logins shouldn't get an AI reply at all. The pattern here puts a **cheap decision model in front of the agent**: Snowflake's `snowflake-decision` ($0.042 per million tokens, public preview Nov 2026) returns *probabilities* for each ticket (needs a human? needs account data? which help article?), and thresholds on those probabilities route each ticket to a template reply, a Cortex Agent, or a person.

The reference implementation is a Japanese support desk for a fictional SaaS ("TaskFlow") with ~220 synthetic tickets — everything in Japanese, prompts in English, **no translation step**. Code: [takimiko-gohan/sf-agent-workflow-pipeline](https://github.com/takimiko-gohan/sf-agent-workflow-pipeline).

## The three routes

| Route | Example | Why |
| --- | --- | --- |
| **auto** (template) | "I forgot my password" | A help article answers it, same for everyone |
| **agent** (Cortex Agent) | "Can we use SSO on our plan?" | Answer depends on the customer's own data |
| **human** (staff) | "Refund last month" / unrecognized login | Money, permissions, or security — AI must not promise anything |

Two design decisions worth copying:

- **Ignore the category the customer picked on the form** — customers pick "How to use" for billing questions; routing must read the ticket text.
- **Quality-check AI answers before sending** — drafts that aren't grounded, don't answer the question, or make a promise needing approval (refund, deadline) go to a human *with* the draft.

## Part 1: Routing with snowflake-decision

`snowflake-decision` is called through `AI_COMPLETE`. You pass a **state** (the situation) and **questions**; instead of free text you get probabilities per option:

```sql
SELECT AI_COMPLETE(
  model  => 'snowflake-decision',
  prompt => TO_JSON({
    'state': 'パスワードを忘れてログインできません。',
    'questions': {
      'category': {
        'type': 'choice',
        'instructions': 'What is this support ticket about?',
        'criteria': {
          'account_access': 'Login, password or SSO',
          'billing':        'Invoices or payments',
          'other':          'Anything else'
        }
      }
    }
  })
);
```

Three question types:

- **`choice`** — which option fits; returns selected option, `confidence`, and a probability for *every* option.
- **`noul`** (sic — that's the docs' spelling) — is this statement true; returns the probability it's true.
- **`score`** — where on an ordered rubric; returns a probability-weighted expected value.

Several questions per call: the routing step asks four at once — `category` (choice, 8 options), `kb_article` (choice, 18 Japanese article titles + "none"), `requires_human` (noul), `needs_account_data` (noul). The quality check reuses the same model with a `score` (is the draft grounded?) and two `noul` questions (does it answer? does it make a risky promise?).

### Why probabilities beat "how confident are you?"

A general LLM writing "0.9" generates that number as free text — nothing ties it to the other options. `snowflake-decision` computes it from the distribution:

- Every option gets a probability; `confidence = 1 − H / ln(n)` where `H = −Σ p·ln(p)` (normalized entropy). ≈1 when concentrated on one option, 0 when spread evenly.
- `score` is an expected value (levels 0/1/2 with probabilities 0.1/0.2/0.7 → 1.6).
- `temperature` and `top_p` are ignored.

**Gotcha:** confidence is *not* the top probability — three options at 0.91/0.06/0.03 give confidence ≈ 0.67, and it shrinks as you add options (19 options with a 0.9 top pick → ≈ 0.79, just under a 0.8 threshold). Tune thresholds against real distributions, not the top pick.

### Pricing context

| Model | Input /M tokens | Output /M tokens |
| --- | --- | --- |
| `snowflake-decision` | $0.042 (only input billed) | — |
| `claude-sonnet-5` (fallback LLM) | $2.40 (1.2 AI credits) | $12.00 (6.0 AI credits) |

AI credits convert at the $2.00/credit global routing rate ($2.20 regional). ~57× cheaper on input than the fallback — running it on every ticket is easy to justify.

### Routing rules

Just thresholds, kept in a config table so they're tunable without code:

- **human**: `requires_human` ≥ 0.5
- **auto**: help-article confidence ≥ 0.8 **and** `needs_account_data` &lt; 0.3
- **agent**: everything else

## Part 2: Orchestration with Pipeline Builder

Pipeline Builder (public preview) is a visual canvas for Snowflake task graphs where Python files and notebooks sit next to SQL; the result lives in a **DCM project** (Database Change Management — object definitions as deployable files). The pipeline processes a whole day's batch per run: the per-ticket route is written to a table column, and each downstream card filters on that column.

The reference pipeline has 14 cards: `T00_PICK_BATCH` → `T10_CLASSIFY` (snowflake-decision) / `T11_CLASSIFY_FALLBACK` (general LLM on failure) → `T20_ROUTE` → `T30_AGENT_ANSWER` (Cortex Agent, Python) / `T31_OVERFLOW_TO_HUMAN` / `T40_AUTO_ANSWER` → `T41_QUALITY_CHECK` / `T42_QUALITY_FALLBACK` → `T45_FINALIZE` → `T50_HUMAN_QUEUE`, plus `T99_RUNSUMMARY` finalizer (always runs last, even on failure).

### Branching on return values

A card sets one **return value per run** (not per ticket) via `SYSTEM$SET_RETURN_VALUE(:rv)`; downstream cards declare dependencies with a condition:

```sql
rv := CASE WHEN n_agent = 0 THEN 'ALL_AUTO'
           WHEN n_agent <= max_rows THEN 'AGENT'
           ELSE 'AGENT_OVERFLOW' END;
CALL SYSTEM$SET_RETURN_VALUE(:rv);
```

```yaml
predecessors:
  - DECISION_PIPE_DB.SUPPORT.T20_ROUTE
condition: SYSTEM$GET_PREDECESSOR_RETURN_VALUE('T20_ROUTE') = 'AGENT_OVERFLOW'
```

The split of responsibilities is the key idea: **per-ticket routing goes in a table column; return values answer batch-level questions** ("does anything downstream need to run today?"). Cards can also run *on failure* — that's how the LLM-fallback cards back up the decision model, the agent, and the quality check.

Run-time JSON config switches modes: `EXECUTE TASK GRAPH ... USING CONFIG = $${"batch_mode": "all"}$$` catches up every unprocessed day instead of one.

### Git-friendly DCM projects

GUI-built pipelines collapse into a single `pipeline.yml` (1,000+ lines here — a merge-conflict magnet). The fix used: keep SQL inside YAML but **split the YAML into one file per card**; `pipeline.yml` holds only graph-level settings (root, finalizer, task defaults) and code bundles. Python cards are packaged as **code bundles** first (`manifest.yml` asset → `code_bundle` resource → task definition with `entrypoint`, `compute_pool`, `runtime_version: V3-CPU-PY3.12`), then the card points at the bundle. Deploy via DCM **Plan** (lists every object to create/change, including owning role) then **Deploy**.

## Part 3: Answering with Cortex Agent

Agent-routed tickets go to a Cortex Agent with two tools: `kb_search` (Cortex Search — managed hybrid vector+keyword over 18 Japanese help articles, using the multilingual embedding model `snowflake-arctic-embed-l-v2.0`) and `account_data` (Cortex Analyst — text-to-SQL over a semantic view of plans/seats/invoices/usage/incidents, with **Japanese synonyms and comments** on tables/columns so customer wording maps to the right columns).

Two instruction details worth copying:

1. **The agent can escalate too** — if the router missed a refund or security issue, the agent declines and hands off (second safety net).
2. **The last line of every reply is a JSON object** with `resolution`, `sources`, `facts` so downstream cards can parse it; the quality check uses `sources`/`facts` as evidence.

Called from the Python card one ticket at a time via `SELECT SNOWFLAKE.CORTEX.DATA_AGENT_RUN('<AGENT_NAME>', ?)`; per-ticket failures are logged and skipped, too many failures raise an error and the failure branch sends agent tickets to humans.

## Results on 13 live tickets

Final routes: **6 auto, 1 agent, 6 human**. Sanity check against ground-truth labels (not an evaluation — n=13): all 4 tickets that truly needed a human went to a human (none slipped to AI); 2 were over-escalated (the router leans cautious at 0.5); 1 ticket needing account data scored 0.27 on `needs_account_data`, just under the 0.3 cutoff, and got a template reply instead — lowering that threshold to ~0.2 would have caught it. Thresholds need tuning on more data; that iteration is cheap precisely because the router is cheap.

## Does it work in non-English?

For this demo, yes: Japanese `state` with English instructions/options routes sensibly; Japanese article titles work as `choice` options; an earlier pipeline version translated tickets to English first — removing the translation step simplified everything. No official supported-language list for `snowflake-decision` was found; treat this as one data point, but try it before building a translation step.

## References

- [Routing Japanese Support Tickets with a $0.04/M-Token Model in Snowflake (DEV.to)](https://dev.to/takimiko_gohan/routing-japanese-support-tickets-with-a-004m-token-model-in-snowflake-ha8)
- [Snowflake Decision: A Decision Model in Cortex AI Functions (Snowflake blog)](https://www.snowflake.com/en/blog/snowflake-decision-cortex-ai-functions/)
- [snowflake-decision public preview release note](https://docs.snowflake.com/en/release-notes/2026/other/2026-11-20-ai-complete-snowflake-decision-public-preview)
- [Reference implementation (GitHub)](https://github.com/takimiko-gohan/sf-agent-workflow-pipeline)

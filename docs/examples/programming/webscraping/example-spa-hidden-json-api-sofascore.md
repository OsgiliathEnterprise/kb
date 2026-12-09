---
title: 'Scraping a JS-Heavy Site via Its Hidden JSON API: The Sofascore Pattern'
diataxis: Example
domain: programming
topic: web-scraping
source: DEV.to Tech News
source_url: https://dev.to/burahan/sofascore-scraper-in-python-scores-xg-and-match-stats-from-the-json-api-3np9
date: 2026-12-09
keywords:
- knowledge-base
- web-scraping
- programming
- examples
---
# Scraping a JS-Heavy Site via Its Hidden JSON API: The Sofascore Pattern

A worked example of the most reliable scraping pattern for modern SPAs: **skip the HTML entirely and call the JSON endpoints the web app itself uses.** Sofascore illustrates every step of the pattern — 403 wall, Turnstile interstitial, discoverable `/api/v1/` client, and the compliance traps. (The source article promotes a paid scraping proxy; the technique below works with any HTTP client — the proxy is a convenience, not a requirement.)

## The pattern, in five steps

1. **Plain `requests.get` on the site returns 403** (or a Cloudflare "Verifying you are human" Turnstile page with no data). Don't fight the HTML layer.
2. **Open DevTools → Network tab and watch the SPA.** Everything the app renders comes from JSON endpoints — for Sofascore they live under `https://www.sofascore.com/api/v1/`.
3. **Enumerate the endpoint grammar** (the tournament id is the trailing number in the site URL: 17 = Premier League, 8 = LaLiga, 7 = Champions League):

| Data | Endpoint |
|---|---|
| Seasons of a tournament | `unique-tournament/{id}/seasons` |
| Matches of a round | `unique-tournament/{id}/season/{season}/events/round/{n}` |
| Finished matches, 30/page | `unique-tournament/{id}/season/{season}/events/last/{page}` |
| Match statistics | `event/{id}/statistics` |
| Goals, cards, VAR timeline | `event/{id}/incidents` (filter `incidentType`: `goal`, `card`, `varDecision`) |

4. **Flatten grouped responses.** `statistics` arrives as blocks→groups→`statisticsItems`, each with a stable `key` and raw numbers in `homeValue`/`awayValue`:

```python
def stats(event_id):
    row = {}
    for block in get(f"event/{event_id}/statistics")["statistics"]:
        if block["period"] != "ALL":
            continue
        for group in block["groups"]:
            for item in group["statisticsItems"]:
                row.setdefault(f"home_{item['key']}", item.get("homeValue"))
                row.setdefault(f"away_{item['key']}", item.get("awayValue"))
    return row   # {"home_expectedGoals": 1.51, "away_expectedGoals": 0.92, ...}
```

`setdefault` dedupes keys repeated across groups. Keep the numbers, not the display strings (`"23/45 (51%)"`).

5. **Budget the requests.** 140 matches × full stats = 155 requests (1 seasons + 14 rounds + 140 stats). With `time.sleep(1)` between calls, one league-season pull takes ~3 minutes.

## The three traps (generalizable to any target)

- **Keys lie, `name` fields don't.** `totalShotsOnGoal` is *all shots*; shots on target is `shotsOnGoal`. Read the `name` of each key once before trusting it.
- **robots.txt is a real boundary.** Sofascore disallows standings and dated pages (`/*/2024-`): season match lists, statistics and incidents are allowed — so **build standings tables from match results instead of scraping the disallowed standings page**. Respect the disallow list; check terms before any commercial use.
- **404 is an answer.** Matches without stats coverage (lower leagues, unplayed fixtures) return 404 on `/statistics` — treat as "no data", not a retryable error.

## Generalization checklist for SPA scraping

1. 403/human-check on HTML → look for a client-side JSON API instead of automating a browser.
2. Derive the id grammar from public site URLs.
3. Fetch the site's robots.txt first; design the crawl to stay inside it.
4. Normalize grouped/nested payloads with dedupe (`setdefault`) and prefer raw numeric fields.
5. Handle no-data statuses semantically; rate-limit conservatively (1 req/s is a fine default).

## References

- **DEV.to — Sofascore Scraper in Python: Scores, xG and Match Stats from the JSON API** (burahan, 2026-12-09): [https://dev.to/burahan/sofascore-scraper-in-python-scores-xg-and-match-stats-from-the-json-api-3np9](https://dev.to/burahan/sofascore-scraper-in-python-scores-xg-and-match-stats-from-the-json-api-3np9)
- **Open-source implementation of this logic (PyPI: sofascore-scraper)**: [https://github.com/bugrahansss/sofascore-scraper](https://github.com/bugrahansss/sofascore-scraper)
- Related in this KB: other notes under `programming/web-scraping/`

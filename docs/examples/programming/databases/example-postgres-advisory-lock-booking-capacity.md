---
title: Race-Safe Capacity Booking with pg_advisory_xact_lock (Drizzle + Next.js)
diataxis: Example
domain: programming
topic: databases
source: DEV.to Tech News
source_url: https://dev.to/daniel_pertu/two-teams-one-last-table-a-booking-form-guarded-by-an-advisory-lock-a-honeypot-that-lies-and-a-3f33
date: 2026-12-10
keywords:
- knowledge-base
- databases
- programming
- examples
---
# Race-Safe Capacity Booking with pg_advisory_xact_lock (Drizzle + Next.js)

A concrete, production `bookTable` server action (130 lines) that solves the classic "two people click at the same moment and both get the last table" problem — plus the defence-in-depth checks around it, in execution order. The **order is most of the design**: cheapest filters first (bots), then rate limit, then request shape, and only then anything that touches a table.

## The core: serialize count-then-insert behind an advisory lock keyed per night

Without a lock, two requests both read "7 of 8" and both insert. A unique index can't help because the rule is "at most **N** confirmed rows per event+date" where N is per-venue data — a unique index cannot count. A trigger could, but that hides business rules in the database. The advisory lock costs one round trip and keeps the logic in two readable lines:

```ts
const outcome = await db.transaction(async (tx) => {
    await tx.execute(sql`SELECT pg_advisory_xact_lock(
        hashtextextended(${'booking:' + event.id + ':' + input.occurrence_date}, 0))`)

    const [counts] = await tx.select({
        teams: sql<number>`count(*)::int`,
        sameName: sql<number>`count(*) FILTER (WHERE lower(team_name) = lower(${input.team_name}))::int`,
    }).from(eventBookingsTable)
      .where(/* this event, this night, status = 'confirmed' */)

    if (event.max_teams !== null && teams >= event.max_teams)
        return { ok: false, error: 'Sorry, that night is fully booked...' }
    if (sameName > 0)
        return { ok: false, error: 'A team with that name is already booked for this night...' }

    await tx.insert(eventBookingsTable).values({ ..., status: 'confirmed', cancel_token })
    return { ok: true, teams: teams + 1 }
})
```

Why each detail matters:

- `pg_advisory_xact_lock` takes a 64-bit key you invent and **releases automatically at commit/rollback** — no unlock to forget (vs. the session-scoped `pg_advisory_lock`, which leaks if you crash between lock and unlock).
- Key = `hashtextextended('booking:<event id>:<date>', 0)` → the lock is **per night**. Teams booking the same Thursday queue behind each other for milliseconds; a different Thursday never waits. Lock the smallest contended thing: a night, not an event, certainly not a table.
- Count and same-name count come from **one query** using `count(*) FILTER (WHERE ...)` → a single read inside the critical section.
- Only `status = 'confirmed'` rows are counted, so cancelling frees capacity with no deletes.

Honest caveat from the author: the race itself is untested ("I trust the database" ≠ "I ran 50 simultaneous requests"). The honest test is a local Postgres plus a `Promise.all` script — not a shared production database.

![Race on the last table: without the lock both requests read 7/8 and insert; the advisory xact lock serializes per-night count+insert](example-postgres-advisory-lock-booking-capacity.svg)

## The checks before the lock, in order

**1. A honeypot that answers "yes".** A hidden field no human fills; if it has content, return a *perfectly normal success* — nothing stored, nothing emailed. A bot told "error" retries with different input; a bot told "success" moves on. It runs **before the rate limiter**, so bot traffic doesn't consume the per-IP budget (trade-off: honeypot hits leave zero trace; a one-line `console.info` would fix that).

**2. Rate limit keyed by address.**

```ts
const { success } = await ratelimit.booking.limit(`book:${await currentRequestIp()}`)
```

8 per 15 minutes per IP — chosen because every booking sends two emails (spam guard), with room for colleagues booking from one office. A `book:` / `cancel:` prefix gives the two forms separate buckets on the same limiter.

**3. Trust nothing the form says.** The form carries an event id and venue slug; the action loads the event, joins the venue, and verifies they match — returning **one message for four failure reasons** (missing, wrong venue, unpublished, bookings off) so a prober learns nothing:

```ts
if (!row || row.venue.slug !== slug || !row.event.is_published || !row.event.booking_enabled) {
    return { ok: false, eventId, error: 'This quiz night is not taking bookings.' }
}
if (!isBookableDate(event, input.occurrence_date, new Date(), PUBLIC_NIGHTS_PER_EVENT)) { ... }
```

`isBookableDate` expands the event schedule and checks membership — so a forged request for a non-offered date is refused by the *same code that generated the page's list*.

**4. Clean text for shape, escape on output.** `cleanText` trims and collapses whitespace — but `\s` in JavaScript does **not** include the zero-width space (U+200B): `"The Quizzards\u200B"` and `"The Quizzards"` become two different teams (you pick one up pasting from chat apps). Strip `U+200B` and friends explicitly. `=SUM(A1)` is stored exactly as typed — correct for the database; the CSV export guards the cell on the way out (clean on input for shape, escape on output for the destination).

**5. Slow work after you have answered.** Emails go out in `after(async () => ...)` (Next.js `after`), with `Promise.all` for the team confirmation + owner notice — the user already has their booking; don't make them wait on SMTP. Crucially, **a failed email never undoes a booking**: the row is committed before the email is attempted, so the worst case is a booked team that gets no message — which is why the confirmation screen itself repeats the night, team name and email. The transaction returns `teams + 1` so the owner notice can say "5 of 8 booked" without a second query.

## Takeaways

- Order checks by who they stop: bots → rate limit → request shape → database.
- Return one message for four reasons.
- Lock the smallest contended resource; use the `xact` form so release is the transaction's job.
- One read inside the lock (`count(*) FILTER`), business rules in application code, not triggers.
- Say what you have not tested.

## References

- [Two teams, one last table: a booking form guarded by an advisory lock, a honeypot that lies... — DEV.to](https://dev.to/daniel_pertu/two-teams-one-last-table-a-booking-form-guarded-by-an-advisory-lock-a-honeypot-that-lies-and-a-3f33)
- [PostgreSQL docs: Advisory Locks](https://www.postgresql.org/docs/current/explicit-locking.html#ADVISORY-LOCKS)
- [The author's rate-limiter post-mortem (a whole pub is one IP address)](https://dev.to/daniel_pertu/a-whole-pub-is-one-ip-address-and-our-rate-limiter-used-to-take-the-venue-offline-gea)

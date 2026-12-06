---
title: 'The Ownership Marker Pattern: Two-Way Sync Without Duplicate Events'
diataxis: Explanation
domain: system-design
topic: Integration-Contracts
source: DEV.to Tech News
source_url: https://dev.to/hassan_iqbal_f557c3498cf7/two-way-calendar-sync-without-duplicate-events-mark-what-you-created-elp
date: 2026-12-06
keywords:
- knowledge-base
- Integration-Contracts
- system-design
- explanations
---
# The Ownership Marker Pattern: Two-Way Sync Without Duplicate Events

Two-way sync between your app and an external system (a calendar, a CRM, a ticket tracker) sounds simple: things added in your app appear there, things added there appear in your app. Build it naively and **every item shows up twice**. This note covers why the loop happens and the marker fix, generalized beyond calendars to any webhook-driven two-way integration.

![Echo loop and marker fix](explanation-two-way-sync-ownership-marker.svg)

## The echo loop

The external system **does not know who created an item — it reports every change**, including your own writes:

1. The user adds a to-do in the app.
2. The app creates the event in the calendar.
3. The calendar sends a webhook: "there is a new event".
4. The app sees a "new" event and adds it as a to-do.

Now the user has the same to-do twice. If step 4 writes back to the calendar, it does not stop at twice — each round trip doubles it.

## The fix: mark what you created

When the app creates an item, it **tags that item as app-created**. The tag travels with the item and is invisible to the user — on Google Calendar this is a *private extended property* that only your app's API client sees.

On every incoming webhook, check the marker first:

| Marker present | Meaning | Action |
| --- | --- | --- |
| Yes | The app made this item itself; it already has it | **Skip** |
| No | The user added this directly in the external system | **Sync it in** |

One check, and both directions keep working.

## Edits and deletes echo too

New events are only a third of the problem. The same echo happens when the app **edits** or **deletes** an item: the calendar reports the change back, and a careless sync applies it a second time or fights with itself. Apply the same rule to every change type the webhook reports:

- Change is on an item the app owns **and the app just made that change** → nothing to do.
- The user edited or deleted an app-owned item in their calendar → the change is real; update the local copy to match.

## Why a marker beats guessing

The tempting alternative is to compare incoming items against local ones by **title and time**. That breaks the first time:

- a user has two real meetings with the same name, or
- a user edits a title.

A marker does not guess. **The item itself says where it came from.** Provenance is carried in the data, not inferred from content — the same reasoning as an idempotency key, except it answers "who authored this?" rather than "have I seen this request?".

## Design checklist for any two-way webhook sync

1. **Decide where the marker lives before writing any sync code.** It must be a field the foreign system stores *with the item* and returns on change notifications (Google Calendar: private extended properties; elsewhere: custom fields, labels, a hidden metadata column).
2. **Set the marker in the same request that creates the item.** If it is added in a second call, the webhook can arrive before the marker does, and the echo slips through. This is a create-and-tag atomicity requirement.
3. **Check the marker on every kind of change the webhook reports** — create, update, delete — not only new items.
4. **Test with two accounts and real webhooks.** The duplicate bug does not show up when you test one direction at a time.

## References

- **Original article (DEV.to):** [Two-way calendar sync without duplicate events: mark what you created](https://dev.to/hassan_iqbal_f557c3498cf7/two-way-calendar-sync-without-duplicate-events-mark-what-you-created-elp)
- **Google Calendar API — extended properties:** [Private properties documentation](https://developers.google.com/workspace/calendar/api/guides/extended-properties)

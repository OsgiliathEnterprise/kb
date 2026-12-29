---
title: Deduplicate and Prioritize Leads with Standard-Library Python
diataxis: Tutorial
domain: programming
topic: python
source: DEV.to Tech News
source_url: https://dev.to/agentopskit_25/dedupe-normalize-and-score-incoming-leads-with-standard-library-python-2k2e
date: '2026-12-29'
keywords:
- knowledge-base
- python
- programming
- tutorials
---
# Deduplicate and Prioritize Leads with Standard-Library Python

The article builds a small lead-intake pipeline using only Python's standard library. It reads JSON, CSV, and plain-text `.eml` files, normalizes field names, deduplicates through a CSV ledger, scores priority, and writes alert drafts. Sending is optional and requires explicit configuration.

The code below preserves the article's important design decisions; it is not a complete drop-in application.

## Normalize input fields

Lowercase keys and convert underscores to spaces so `full_name`, `Full Name`, and `full name` map to the same alias. Pick the first non-empty value, trim whitespace, and lowercase email addresses:

```python
def clean(value) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()

def normalize(raw: dict, default_source: str = "form") -> dict:
    lowered = {
        str(k).strip().lower().replace("_", " "): v
        for k, v in raw.items() if k
    }

    def pick(*keys):
        for key in keys:
            if key in lowered and clean(lowered[key]):
                return clean(lowered[key])
        return ""

    return {
        "received_at": pick(
            "received at", "submitted at", "timestamp", "date"
        ) or datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "name": pick("name", "full name", "your name", "contact"),
        "email": pick("email", "e-mail", "email address", "from").lower(),
        "phone": pick("phone", "phone number", "tel", "mobile"),
        "company": pick("company", "business", "organisation", "organization"),
        "source": pick("source", "form", "channel") or default_source,
        "message": pick("message", "details", "enquiry", "inquiry", "body", "comments"),
    }
```

For an email sender such as `"Jordan Pike" <jordan@example.com>`, extract the address and use the display name only when no name was supplied. Missing timestamps become current UTC time, so repeated imports can produce different timestamps even when the lead ID is stable.

## Create a stable deduplication key

The article hashes the lowercased email and the first 200 characters of the lowercased message:

```python
def lead_id(email: str, message: str) -> str:
    key = (email.lower() + "|" + message.lower()[:200]).encode("utf-8")
    return hashlib.sha1(key).hexdigest()[:12]
```

This makes the same address and message produce the same ID despite field-order or timestamp changes. It is a deduplication heuristic, not a security hash. A one-word message change creates a new ID; blank-email records with the same message can collide.

## Score priority

```python
HOT_WORDS = (
    "urgent", "asap", "quote", "pricing", "budget",
    "this week", "deadline", "demo",
)

def priority_for(lead: dict) -> str:
    text = (lead.get("message", "") + " " + lead.get("company", "")).lower()
    score = sum(1 for word in HOT_WORDS if word in text)
    if lead.get("phone"):
        score += 1
    if score >= 2:
        return "hot"
    return "warm" if score == 1 else "normal"
```

The keyword list is English and intentionally editable. Matching is by substring, so `demo` can match inside a longer word. Treat the score as a review hint, not a deliverability or fraud decision.

## Process files and drafts

Use `csv.DictReader` with `utf-8-sig` for spreadsheets, `json.loads` for JSON, and `email.parser.BytesParser` for `.eml`. The article's processing loop:

1. Loads previously seen IDs from the ledger.
2. Marks invalid email addresses as `needs_review`.
3. Skips IDs already present in the ledger.
4. Appends new leads and writes an alert draft.
5. Optionally sends through Slack or SMTP only when `--send` and the corresponding environment variables are present.
6. Records per-file and per-alert errors without stopping the whole batch.

The CLI exposes `--input`, `--ledger`, `--outbox`, and `--send`. Default paths are `out/leads.csv` and `out/outbox`. SMTP uses `SMTP_HOST`, `SMTP_PORT`, optional `SMTP_STARTTLS`, `SMTP_USER`, and `SMTP_PASSWORD`; Slack uses `SLACK_WEBHOOK_URL`.

## References

- [DEV.to tutorial with sample inputs and complete script](https://dev.to/agentopskit_25/dedupe-normalize-and-score-incoming-leads-with-standard-library-python-2k2e)

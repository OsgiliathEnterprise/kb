---
title: Filter SEC EDGAR Form D Filings for Operating Companies
diataxis: How-to Guide
domain: data-engineering
topic: data-contracts
source: DEV.to Tech News
source_url: https://dev.to/aloftwatch/how-to-filter-sec-form-d-operating-companies-above-1m-and-drop-hedge-funds-using-official-edgar-2hgl
date: '2026-12-29'
keywords:
- knowledge-base
- data-contracts
- data-engineering
- how-to
---
# Filter SEC EDGAR Form D Filings for Operating Companies

Form D can identify a securities offering, but form type alone does not establish that an issuer is an operating company. The source workflow queries SEC full-text search with `forms=D,D/A`, fetches each filing's `primary_doc.xml`, excludes selected investment-fund industries, and keeps records with `totalAmountSold >= 1000000`. This is a screening heuristic, not a legal classification.

## Procedure

1. Query SEC EDGAR's official full-text search API with `forms=D,D/A` and an explicit date range. The endpoint is `https://efts.sec.gov/LATEST/search-index`.
2. Send a descriptive `User-Agent` with an application name and contact address, and throttle requests according to SEC's fair-access rules. Do not embed credentials in the query or code.
3. For each hit, use its accession number and CIK to retrieve `primary_doc.xml` from `www.sec.gov/Archives/edgar/data/{cik}/{accession-no-dashes}/primary_doc.xml`. Parse XML with a real XML parser rather than regular expressions; namespaces and optional fields vary.
4. Exclude `industryGroupType` values such as `Pooled Investment Fund`, `Investment Fund`, `Hedge Fund`, `Private Equity Fund`, `Venture Capital Fund`, and `Other Investment Fund` according to your documented policy.
5. Apply the sold-amount threshold to `totalAmountSold`, not to `totalOfferingAmount`: an issuer can authorize a large offering while reporting zero sold. Preserve both values and the raw XML for audit.
6. Keep ambiguous records in a review queue. Validate a sample manually against EDGAR before using the output for investment, compliance, or production decisions.

## Minimal API request shape

```python
import urllib.parse
import urllib.request

params = urllib.parse.urlencode({
    "forms": "D,D/A",
    "dateRange": "custom",
    "startdt": "2026-12-22",
    "enddt": "2026-12-29",
})
request = urllib.request.Request(
    "https://efts.sec.gov/LATEST/search-index?" + params,
    headers={"User-Agent": "Example Research contact@example.com"},
)
with urllib.request.urlopen(request, timeout=30) as response:
    print(response.read().decode("utf-8")[:1000])
```

The request was tested on 2026-12-29: HTTP 200, 361 total hits, and 100 hits returned on the first page. An initial transient HTTP 500 was retried successfully; production code should still handle retries and throttling.

An index hit contains identifiers and display names, not the offering amounts. A production pipeline must validate the JSON schema, paginate as supported by the API, cache responses, and store raw evidence.

## XML screening function

```python
from decimal import Decimal
import xml.etree.ElementTree as ET

FUND_TYPES = {
    "Pooled Investment Fund", "Investment Fund", "Hedge Fund",
    "Private Equity Fund", "Venture Capital Fund", "Other Investment Fund",
}
FIELDS = {
    "industryGroupType", "totalAmountSold",
    "totalOfferingAmount", "federalExemptionsExclusions",
}

def local_name(tag):
    return tag.rsplit("}", 1)[-1]

def parse_amount(text):
    if not text:
        return Decimal(0)
    cleaned = "".join(c for c in text if c.isdigit() or c == ".")
    return Decimal(cleaned or "0")

def screen_filing(xml_bytes):
    root = ET.fromstring(xml_bytes)
    fields = {}
    for element in root.iter():
        key = local_name(element.tag)
        if key in FIELDS:
            fields[key] = (element.text or "").strip()

    industry = fields.get("industryGroupType", "")
    sold = parse_amount(fields.get("totalAmountSold"))
    offering = parse_amount(fields.get("totalOfferingAmount"))
    return {
        "industry": industry,
        "amountSold": str(sold),
        "totalOfferingAmount": str(offering),
        "keep": sold >= Decimal(1000000) and industry not in FUND_TYPES,
        "rawFields": fields,
    }
```

The function was executed against a real SEC `primary_doc.xml` example. It returned `industryGroupType=Other Real Estate`, `totalAmountSold=0`, `totalOfferingAmount=7000000`, and `keep=False`, demonstrating why the authorization amount must not be treated as money sold.

## SEC access and output constraints (verified 2026-12-29)

- The SEC's fair-access guidance limits each user to no more than 10 requests per second across machines and reserves the right to block excessive requesters. Use efficient, throttled downloads rather than treating the limit as a target.
- For an entity-level downstream feed, retain only documented fields such as record ID, entity name, CIK, location, industry, amount, and canonical filing URL; keep raw XML and source provenance for audit, and strip personal contact or officer details unless there is a documented need.

## Data-quality and privacy rules

- Amount fields may use different formatting; normalize them to a documented currency and unit while preserving the raw value.
- A keyword match for `hedge` is not proof of hedge-fund status; use the structured industry field and manual review for ambiguous cases.
- Filing date is not necessarily offering date.
- Form D XML can include personal contact details. Keep downstream output entity-level and strip personal emails, phone numbers, and officer names unless there is a documented need.
- Do not publish a filtered dataset without provenance, raw evidence, and a reproducible filter specification.

## References

- [DEV.to article: curl/JavaScript workflow and XML fields](https://dev.to/aloftwatch/how-to-filter-sec-form-d-operating-companies-above-1m-and-drop-hedge-funds-using-official-edgar-2hgl)
- [SEC EDGAR full-text search](https://www.sec.gov/search-filings)
- [SEC developer resources and fair-access guidance](https://www.sec.gov/about/developer-resources)
- [Example SEC primary document](https://www.sec.gov/Archives/edgar/data/2006028/000200602826000001/primary_doc.xml)

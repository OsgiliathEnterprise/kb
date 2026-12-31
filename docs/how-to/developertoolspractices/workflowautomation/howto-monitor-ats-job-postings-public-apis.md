---
title: Monitor Job Postings through ATS Career-Site Endpoints
diataxis: How-to Guide
domain: developer-tools-practices
topic: workflow-automation
source: DEV.to Tech News
source_url: https://dev.to/anton_campen/how-to-monitor-new-job-postings-from-workday-greenhouse-and-lever-career-sites-without-scraping-2m1b
date: '2026-12-30'
keywords:
- knowledge-base
- workflow-automation
- developer-tools-practices
- how-to
---
# Monitor Job Postings through ATS Career-Site Endpoints

Company career pages often use applicant tracking systems with public JSON endpoints. Reading those endpoints directly avoids LinkedIn scraping, logins, and rate-limit friction, but each ATS has its own schema and operational limits.

## Procedure

1. **Identify the ATS and board from the career URL.** Greenhouse uses `boards.greenhouse.io/{board}` or `job-boards.greenhouse.io/{board}`; Lever uses `jobs.lever.co/{company}`; Ashby uses `jobs.ashbyhq.com/{board}`; Workday URLs contain tenant, host, and site.
2. **Call the endpoints used by the career page.**

   ```text
   Greenhouse  GET  https://boards-api.greenhouse.io/v1/boards/{board}/jobs?content=true
   Lever       GET  https://api.lever.co/v0/postings/{company}?mode=json
   Ashby       GET  https://api.ashbyhq.com/posting-api/job-board/{board}?includeCompensation=true
   Workday     POST https://{tenant}.{wdN}.myworkdayjobs.com/wday/cxs/{tenant}/{site}/jobs
   ```

   Workday expects a JSON body with `appliedFacets`, `limit`, `offset`, and `searchText`, and returns `jobPostings` pages.

3. **Normalize to stable IDs.** For example, use `gh:{board}:{job.id}`, `lever:{company}:{job.id}`, `ashby:{board}:{job.id}`, and a Workday ID derived from `externalPath`. Keep title and URL alongside the ID.
4. **Diff against persisted seen IDs.** Report only unseen IDs and update state atomically after notification. Otherwise a crash can produce duplicates or a failed page can look like mass removals.
5. **Handle Workday pagination and caps.** The article observes 20 jobs per page and an approximately 2,000-result cap per search; split large boards by facets such as location or category and merge results.
6. **Minimize personal data.** Some responses contain recruiter details or descriptions; avoid storing fields you do not need.

These career-site endpoints should be treated as integration contracts to verify against current vendor documentation, not as a universal stable API. For a small number of boards, a seen-ID script is sufficient; larger fleets benefit from a maintained normalizer with explicit baseline, new, and removed states.

## References

- [Original article with Python implementation and operational caveats](https://dev.to/anton_campen/how-to-monitor-new-job-postings-from-workday-greenhouse-and-lever-career-sites-without-scraping-2m1b)

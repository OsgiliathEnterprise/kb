---
title: Track Job Applications From Gmail in Google Sheets with Apps Script
diataxis: How-to Guide
domain: developer-tools-practices
topic: workflow-automation
source: DEV.to Tech News
source_url: https://dev.to/mowa/how-to-automatically-track-job-applications-from-gmail-in-google-sheets-free-o30
date: '2026-12-27'
keywords:
- knowledge-base
- workflow-automation
- developer-tools-practices
- how-to
---
# Track Job Applications From Gmail in Google Sheets

This workflow uses Google's own Apps Script runtime: search Gmail, classify status emails with rules, write or update one row per application, and install a daily trigger. No AI key or external tracker is required.

## 1. Create the tracker and script

Create a sheet tab named `Tracker` with headers `Company | Role | Status | Date | Subject`. Open **Extensions → Apps Script** and add the functions below.

Use a focused Gmail query so newsletters and promotions do not become applications:

```text
newer_than:180d -category:promotions
("thank you for applying" OR "application received" OR "we received your application"
 OR "not moving forward" OR "other candidates" OR "interview" OR "assessment")
-"jobs you may like" -"job alert"
```

## 2. Classify before extracting company names

Check strong signals first. Rejection phrases must win over the incidental word “interview”:

```javascript
const RULES = [
  { status: 'Rejected', re: /not (be )?moving forward|other candidates|decided not to|unfortunately/i },
  { status: 'Offer', re: /offer letter|pleased to offer|extend an offer/i },
  { status: 'Assessment', re: /assessment|coding challenge|hackerrank|codesignal|take-home/i },
  { status: 'Interview', re: /interview|schedule a (call|time)|calendly/i },
  { status: 'Applied', re: /thank you for applying|application (was )?received|received your application/i },
];

function classify(text) {
  for (const rule of RULES) {
    if (rule.re.test(text)) return rule.status;
  }
  return null;
}
```

Extract the company from the sender display name, with the sender domain as fallback. Key rows by **company + role** so different applications at one company do not merge. Use an explicit `Role: ...` or `Position: ...` in the subject when available; otherwise the example uses `unknown`.

## 3. Update rows without moving a terminal status backwards

```javascript
function guessCompany(msg) {
  const from = msg.getFrom() || '';
  const display = from.includes('<') ? from.slice(0, from.indexOf('<')) : from;
  const cleaned = display.replace(/^["']|["']$/g, '').trim();
  if (cleaned && !cleaned.includes('@')) return cleaned;
  const address = (from.match(/<([^>]+)>/) || [null, from])[1];
  const domain = (address.split('@')[1] || '').toLowerCase();
  return domain.split('.')[0] || 'Unknown';
}

function guessRole(msg) {
  const subject = msg.getSubject() || '';
  const match = subject.match(/(?:role|position)\s*:\s*(.+?)(?:\s+(?:[|—-])\s+.*)?$/i);
  return match ? match[1].trim().toLowerCase() : 'unknown';
}

function applicationKey(company, role) {
  return `${company.toLowerCase()}::${role.toLowerCase()}`;
}

function scanInbox() {
  const sheet = SpreadsheetApp.getActive().getSheetByName('Tracker');
  const data = sheet.getDataRange().getValues();
  const rowByKey = new Map();
  data.slice(1).forEach((row, i) => {
    rowByKey.set(applicationKey(String(row[0]), String(row[1])), i + 2);
  });

  const query = 'newer_than:180d -category:promotions ("thank you for applying" OR "application received" OR "not moving forward" OR "interview" OR "assessment")';
  const threads = GmailApp.search(query, 0, 200);

  threads.forEach(thread => thread.getMessages().forEach(msg => {
    const body = msg.getPlainBody() || '';
    const status = classify((msg.getSubject() || '') + ' ' + body.slice(0, 3000));
    if (!status) return;
    const company = guessCompany(msg);
    const role = guessRole(msg);
    const key = applicationKey(company, role);
    const row = rowByKey.get(key);

    if (!row) {
      sheet.appendRow([company, role, status, msg.getDate(), msg.getSubject()]);
      rowByKey.set(key, sheet.getLastRow());
      return;
    }

    const current = sheet.getRange(row, 3).getValue();
    if (current === 'Rejected') return;
    if (status === 'Rejected' || statusRank(status) > statusRank(current)) {
      sheet.getRange(row, 3, 1, 3).setValues([[status, msg.getDate(), msg.getSubject()]]);
    }
  }));
}

function statusRank(status) {
  return { Applied: 1, Assessment: 2, Interview: 3, Offer: 4 }[status] || 0;
}
```

The explicit `Rejected` handling matters: a simple numeric rank in which `Offer` and `Rejected` have the same value will not make a later rejection win.

## 4. Run and schedule

Run `scanInbox` once and approve the requested Gmail and Sheets scopes. Then install a time-driven trigger:

```javascript
function installDailyTrigger() {
  ScriptApp.newTrigger('scanInbox').timeBased().everyDays(1).create();
}
```

Add a formula such as `=IF(AND(C2="Applied", TODAY()-D2>21), "Ghosted", "")` to flag applications with no later status after 21 days.

## Operational limits

- Apps Script can stop after about six minutes; process large inboxes in batches and persist the position.
- The regular expressions are English-only.
- Google may show an “unverified app” warning for a script running in your own account; review **Advanced** before continuing.
- Keep manual notes in a column the script never writes.

Related spreadsheet-only workflow: [Build a Google Sheets Job Follow-up Tracker](howto-google-sheets-job-follow-up-formulas.md).

## References

- [DEV.to article: automatically track job applications from Gmail in Google Sheets](https://dev.to/mowa/how-to-automatically-track-job-applications-from-gmail-in-google-sheets-free-o30)
- [Google Apps Script GmailApp reference](https://developers.google.com/apps-script/reference/gmail/gmail-app)

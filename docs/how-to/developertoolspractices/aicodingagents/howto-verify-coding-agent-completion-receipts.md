---
title: Verify coding agent completion with diffs, tool records, and test receipts
diataxis: How-to Guide
domain: developer-tools-practices
topic: ai-coding-agents
source: DEV.to Tech News
source_url: https://dev.to/yueyuapi/your-coding-agent-said-done-but-did-it-actually-call-the-tools-a-receipt-checklist-51g6
date: 2027-01-01
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- how-to
---
# Verify coding agent completion with diffs, tool records, and test receipts

Treat “Done” and “all tests pass” as claims, not results. A reliable acceptance check looks for artifacts: the actual diff, tool-call records, command exit codes, and reproducible test output.

## Two-minute receipt checklist

1. **Inspect the working tree**

   ```shell
   git status --short
   git diff --stat
   ```

   An empty diff contradicts a claim that files were edited. Unexpected paths or whitespace-only changes also deserve attention.

2. **Inspect the actual tool calls**

   Expand the transcript and confirm that edit and shell tools were called for the files named in the summary. Check that the calls happened after the relevant plan, not in an earlier unrelated turn. If the client does not retain tool calls, that is a tooling problem to fix before delegating important work.

3. **Re-run the exact claimed test command**

   ```shell
   npm test -- parser.test.ts
   echo $?
   ```

   Use the exact command and arguments the agent reported, then check the exit code. This catches tests run before the edit, a subset reported as the full suite, and scripts that print failures but exit zero.

4. **Verify paths and timestamps**

   ```shell
   ls -lt src/
   ```

   Confirm that the file changed in the directory the application actually imports. This catches edits to generated copies, backups, or duplicate checkouts.

5. **Request exact output when something is inconsistent**

   Ask for the last five lines of test output and the exit code rather than another summary. Independently rerun the command; a quoted receipt is supporting evidence, not a substitute for verification.

## Build receipts into the task

Use a fixed final-answer format requiring:

- every command run and its exit code;
- `git diff --stat` output;
- the exact final lines of test output;
- an explicit statement when a command was not run.

Keep tasks small and verifiable. For example, “Make `pytest tests/test_auth.py` pass without modifying the tests, and show the diff” has a clearer end state than “refactor the auth module.”

## Keep verification affordable

A second, cheaper model can review only the diff and original task for scope creep or contradictions. Do not send the whole conversation unless needed, and watch per-call usage so a retry loop does not cost more than the implementation it verifies.

## References

- [Your Coding Agent Said “Done” — But Did It Actually Call the Tools?](https://dev.to/yueyuapi/your-coding-agent-said-done-but-did-it-actually-call-the-tools-a-receipt-checklist-51g6) — original RSS article; this note records the technical checklist, not the article's promotional disclosure

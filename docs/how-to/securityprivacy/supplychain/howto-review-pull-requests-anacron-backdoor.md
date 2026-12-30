---
title: 'Review Pull Requests Before Execution: An Anacron Backdoor Playbook'
diataxis: How-to Guide
domain: security-privacy
topic: supply-chain
source: DEV.to Tech News
source_url: https://dev.to/manhminno/the-anacron-backdoor-looked-like-a-bug-fix-here-is-how-i-read-pull-requests-now-3ffh
date: '2026-12-29'
keywords:
- knowledge-base
- supply-chain
- security-privacy
- how-to
---
## Goal

Triage an untrusted pull request before executing its code. The approach in the source article is a heuristic diff scan followed by human review and an isolated test run; it is not an automated backdoor detector.

The underlying incident is the anacron `CVE-2026-159651` root backdoor. See the [canonical anacron explanation](../../../explanations/securityprivacy/supplychain/explanation-anacron-cve-2026-159651-root-backdoor.md) for affected versions and commit details.

## Procedure

1. Identify the PR number and inspect its title, changed files, and diff size. A routine bug-fix title with a large file count deserves extra scrutiny.
2. Save the following heuristic script as `prcheck.py`. It examines added diff lines for command execution, temporary files, network calls, long encoded text, hidden characters, and install/CI triggers.
3. Pipe the PR diff into the script:

   ```bash
   gh pr diff 123 | python3 prcheck.py
   ```

   Replace `123` with the actual PR number. `gh pr diff` neutralizes terminal escape sequences by default; do not enable verbatim escape output unless it is specifically needed.

4. Manually inspect the complete diff and affected files. Look for payloads in unchanged code, split strings, subtle file changes, and behavior outside the stated purpose.
5. Test in an isolated container or VM without production credentials or sensitive data.
6. After review, merge the exact head commit that was inspected:

   ```bash
   gh pr merge 123 --match-head-commit SHA
   ```

   Replace `SHA` with the reviewed commit. This prevents merging a newer head different from the reviewed diff.

## Heuristic script

```python
import re
import sys

CHECKS = {
    "runs a command": r"\b(exec[lv]?[pe]?|system|popen|spawn|execSync|execFile|eval|child_process|subprocess)\b\s*\(?",
    "temp file": r"/tmp/|tmpdir|mkstemp|TEMP\b",
    "network": r"https?://|\bfetch\(|\bcurl\b|\bwget\b|socket\(",
    "long encoded text": r"[A-Za-z0-9+/_=-]{40,}",
    "hidden character": r"[\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff]",
    "runs on install/CI": r"(pre|post)install|pull_request_target|\.github/workflows",
}

name, added = "?", 0
for line in sys.stdin:
    if line.startswith("+++ "):
        name = line[6:].strip()
    elif line.startswith("+"):
        added += 1
        for label, pattern in CHECKS.items():
            if re.search(pattern, line):
                print(f"{label:20} {name}: {line[1:].strip()[:100]}")
print(f"{added} lines added")
```

A local synthetic-diff smoke test matched `system("id")` and `https://example.com` and counted three added lines. This verifies the script mechanics only; it does not establish detection coverage for real malicious PRs.

## Limitations

The script reads only added lines. It can miss payloads in existing code, obfuscation across multiple lines, and any pattern not represented in `CHECKS`. A clean scan is not a security approval. Treat the script as a triage aid and keep the human and isolation steps.

## References

- [The anacron backdoor looked like a bug fix — PR-review approach — DEV.to](https://dev.to/manhminno/the-anacron-backdoor-looked-like-a-bug-fix-here-is-how-i-read-pull-requests-now-3ffh)
- [Openwall OSS Security disclosure for CVE-2026-159651](https://www.openwall.com/lists/oss-security/2026/12/24/12)
- [GitHub CLI: `gh pr diff`](https://cli.github.com/manual/gh_pr_diff)
- [GitHub CLI: `gh pr merge`](https://cli.github.com/manual/gh_pr_merge)

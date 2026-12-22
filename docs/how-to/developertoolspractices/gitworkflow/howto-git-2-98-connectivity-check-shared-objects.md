---
title: Optimizing Git 2.98 Connectivity Checks and Shared Object Storage
diataxis: How-to Guide
domain: developer-tools-practices
topic: git-workflow
source: HackerNews
source_url: https://blog.github.com/open-source/git/highlights-from-git-2-98/
date: 2026-12-22
keywords:
- knowledge-base
- git-workflow
- developer-tools-practices
- how-to
---
# Optimizing Git 2.98 Connectivity Checks and Shared Object Storage

Git 2.98 adds an incremental connectivity check for fetches and pushes into large repositories. The default remains `full`; opt in with:

```bash
git config transfer.connectivityCheck auto
```

`auto` currently selects the incremental algorithm for up to 1,000 incoming commits and falls back to the full check otherwise. Use `transfer.connectivityCheck=auto=<n>` to choose a different cutoff. Clones, pushes into empty repositories, and fetches that establish a new shallow boundary always use the full check.

The incremental algorithm walks incoming commits from oldest to newest and descends only into tree entries whose object IDs differ from their parents. Unchanged subdirectories therefore cost a comparison rather than a full recursive walk. The trade-off is that a large batch of commits can be slower than the existing full check.

In the article's synthetic 200,000-file repository, a one-file push took 68–72 ms with `full` versus 19–20 ms with `incremental`. GitHub reported 68–98% less CPU spent on connectivity checks across eleven large monorepos and a reduction in 95th-percentile check time from 147 ms to 58 ms.

## Trust model and other useful Git 2.98 changes

The incremental algorithm's correctness argument is inductive: the existing references establish a trusted boundary, each incoming commit is verified against its already-trusted parent trees in topological order, and its verified tree becomes trusted for descendants. Large boundary trees can still dominate the cost, so benchmark the actual repository rather than assuming every small push is faster.

- Shared object storage: packs are checked before loose objects again, shallow fetches stop at the new boundary, and push quarantine no longer enumerates the repository's own refs as alternates a second time.
- Squash a range without an interactive rebase todo list: `git history squash HEAD~3..HEAD~1`.
- Automatically use `.git-blame-ignore-revs` from the working-tree root or `HEAD` in a bare repository.
- Match shared config by hostname:

  ```ini
  [includeIf "hostname:work-*"]
        path = ~/.gitconfig-work
  ```

- Disable every hook of one event, including scripts in the hooks directory: `git config hook.pre-commit.enabled false`.
- Ask an empty remote which object format it uses: `git ls-remote --show-object-format ./empty.git`.

## References

- [GitHub Blog: Highlights from Git 2.98](https://blog.github.com/open-source/git/highlights-from-git-2-98/)
- [Git 2.98 release notes](https://github.com/git/git/blob/v2.98.0/Documentation/RelNotes/2.98.0.adoc)
- [Connectivity-check technical document](https://github.com/git/git/blob/v2.98.0/Documentation/technical/connectivity-check.adoc)
- [Git 2.98 connectivity-check manual](https://git-scm.com/docs/connectivity-check/2.98.0)
- [Git 2.98 transfer configuration](https://github.com/git/git/blob/v2.98.0/Documentation/config/transfer.adoc)

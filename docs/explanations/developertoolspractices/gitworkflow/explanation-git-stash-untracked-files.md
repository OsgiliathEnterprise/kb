---
title: Why git stash Leaves New Files Behind — and How -u and -a Fix It
diataxis: Explanation
domain: developer-tools-practices
topic: git-workflow
source: DEV.to Tech News
source_url: https://dev.to/autocatsol/git-stash-leaves-the-new-file-behind-and-that-is-by-design-2m7c
date: 2026-12-20
keywords:
- knowledge-base
- git-workflow
- developer-tools-practices
- explanations
---
# Why git stash Leaves New Files Behind — and How -u and -a Fix It

A branch is half finished, a colleague asks for a fix on another one, and
`git stash` is the one-line way to put the work aside. It comes back with
everything **except the new file**, which is still sitting in the working tree.
This is not a bug: the stash did exactly what it documents.

## The mental model: a stash is a difference from HEAD

`git stash push` records the working tree and the index **as they differ from
`HEAD`**. An untracked file is not a difference from `HEAD` — git was never told
about it — so there is nothing to record. In a tree with one modified file, one
staged new file, and one untracked file, the plain stash took two files,
reported two insertions, and left `?? new.txt` in the status.

The `??` is the tell: git has not been asked to track the file, and untracked
files sit outside every command that talks about "the content git knows".

## Three commands, one difference

| Command | Tracked changes | New files | Ignored files |
| --- | --- | --- | --- |
| `git stash` | yes | no | no |
| `git stash -u` (`--include-untracked`) | yes | yes | no |
| `git stash -a` (`--all`) | yes | yes | yes |

`-u` is the flag most people mean. `git status --short` answers which one a tree
needs: any line beginning with `??` is only taken by `-u` or `-a`. `-a` also
sweeps `.gitignore`d files — convenient to get a "fresh clone" tree, dangerous
when your ten-minute build output disappears with the stash.

### The reporting trap

After a `-u` stash, `git stash show --stat` still lists **only the tracked
files**, because untracked content lives in a *third parent commit* of the stash
commit. Make it visible with either:

```bash
git stash show --include-untracked --stat
git ls-tree -r --name-only stash@{0}^3   # contents of the hidden untracked commit
```

A stash with `-u` is therefore a merge commit with three parents: HEAD base,
index state, and untracked files.

## "Nothing to save" is a success, not a failure

When the only change is an untracked file, a plain stash prints
`No local changes to save` and **exits 0**. It did not fail. This matters for
scripts: a CI step that stashes, builds, and pops runs straight through with
the new file still in place — the build can pick it up and ship an artifact
that includes work you thought you had put away. Check `??` lines explicitly
if a script depends on a clean tree.

## Getting the work back

- `git stash pop` — restores and drops the entry.
- `git stash apply` — restores and keeps the entry (use when the same changes
  must land on two branches).
- A stash is **local and never pushed** — it is not a backup.
- The destructive shortcut people reach for instead, `git reset --hard`,
  deletes the work rather than storing it; a stash is the undoable version.

Daily driver — three lines:

```bash
git stash push -u -m wip
git stash list
git stash pop
```

## Version footnotes and one data-loss bug

Verified against the current `git-stash` man page (Git 2.56): `push`/`save`
accept `-u | --include-untracked` and `-a | --all`, and — contrary to the
common complaint — `git stash show` itself learned `-u | --include-untracked |
--only-untracked`, so `git stash show -u --stat` works without the `ls-tree`
trick; set `stash.showIncludeUntracked=true` to make it the default.
`git stash save` is deprecated in favour of `git stash push`.

Upgrade warning: Git **2.33–2.34** had a bug that could silently *lose*
untracked files when stashing/applying in the presence of conflicts; fixed in
Git 2.35. If your `-u` workflows run on 2.33/2.34, upgrade before trusting a
stash with new files.

## References

- Original article: [git stash leaves the new file behind, and that is by design](https://dev.to/autocatsol/git-stash-leaves-the-new-file-behind-and-that-is-by-design-2m7c)
- Upstream write-up: [git stash and untracked files](https://autocatsol.com/qa/git-stash-untracked-files)
- Verified against `git-stash(1)` man page (Git 2.56: stash show -u/--only-untracked, stash.showIncludeUntracked, save deprecated) + Git 2.33–2.34 untracked-loss bug fixed in 2.35, 2026-12-20 (KB Zookeeper enrichment)
- Related: [[tutorial-git-github-basics]]

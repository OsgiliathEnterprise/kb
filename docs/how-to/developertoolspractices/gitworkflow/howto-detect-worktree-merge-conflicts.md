---
title: Detect worktree merge conflicts with git merge-tree
diataxis: How-to Guide
domain: developer-tools-practices
topic: git-workflow
source: DEV.to Tech News
source_url: https://dev.to/bbt-it/trovare-i-conflitti-tra-i-worktree-di-claude-code-prima-del-merge-con-git-merge-tree-e-osfoundry-3fjk
date: '2026-12-29'
keywords:
- knowledge-base
- git-workflow
- developer-tools-practices
- how-to
---
# Detect worktree merge conflicts with git merge-tree

Checking each agent worktree branch against an unchanged `main` only proves that each branch can fast-forward. It does not reveal conflicts between two branches that will later be merged together. Use pairwise merge simulations before merging.

## 1. Compare branches without changing the checkout

```bash
git merge-tree --write-tree --name-only \
  worktree-winter-menu worktree-price-update
echo $?
```

The modern `--write-tree` mode performs a merge without creating a commit or reading or writing the index and working tree. It can create a tree object representing the prospective merge result.

For the normal two-branch form, the exit status means:

- `0`: clean merge
- `1`: merge conflicts
- anything else: an error that prevented the merge from starting or completing

Do not interpret an empty conflict list as proof of a clean merge; check the exit status. With `--stdin`, the status protocol is different: official Git documentation says status `0` is returned for both clean and conflicted individual merges, so parse the merge-status records instead.

## 2. Check every relevant pair

For `n` branches, there are `n(n-1)/2` pairs. A small repository can be checked with a shell loop; larger sets can use `git merge-tree --stdin` to avoid repeated process startup.

A clean result against `main` is not sufficient. In the source example, `worktree-winter-menu` and `worktree-price-update` each fast-forward from `main`, but their changes to `prices.csv` conflict when merged with each other.

## 3. Use the result to choose the merge order

Land branches that have no conflicts first. For a conflicting pair, decide which side should be rebased or rewritten before merging. Moving the conflict into a later merge with `main` does not remove it; it only changes who must resolve it.

A clean merge only means Git could combine the textual changes. It does not prove type compatibility, migration compatibility, or runtime correctness. Run tests on the merged result.

## 4. Account for changes that are not yet branches

`git merge-tree` sees commits, not uncommitted agent writes or sandbox files. A separate sandbox or merge-request workflow is needed if those changes must be checked before they become a branch. Do not expect a clean pairwise Git check to cover them.

## References

- [Original DEV.to article — Find worktree conflicts before merging with git merge-tree](https://dev.to/bbt-it/trovare-i-conflitti-tra-i-worktree-di-claude-code-prima-del-merge-con-git-merge-tree-e-osfoundry-3fjk)
- [Official Git documentation — git merge-tree output and exit statuses](https://git-scm.com/docs/git-merge-tree)

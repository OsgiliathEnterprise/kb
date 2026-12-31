---
title: 'Git and GitHub basics: publish a first repository'
diataxis: Tutorial
domain: programming
topic: git
source: DEV.to Tech News
source_url: https://dev.to/shivam4o4/git-and-github-everything-i-wish-i-knew-as-a-beginner-52pg
date: '2026-12-31'
keywords:
- knowledge-base
- git
- programming
- tutorials
---
# Git and GitHub basics: publish a first repository

Git records local history; GitHub hosts and shares repositories. This tutorial follows the article's first-project workflow and adds verification details from the official Git documentation.

## Create and upload a repository

1. Create an empty repository on GitHub.
2. In the local project directory, run:

   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git branch -M main
   git remote add origin YOUR_REPOSITORY_URL
   git push -u origin main
   ```

3. Replace `YOUR_REPOSITORY_URL` with the new GitHub repository URL and confirm that the push succeeds.

## Verification details from official Git documentation

- `git init` creates the repository's `.git` directory and is safe to rerun in an existing repository; it does not overwrite existing content. `git init -b main` can select the initial branch directly instead of renaming it afterward.
- `git add .` stages the files' content as it exists at that moment. Later edits must be staged again before another commit; use `git status` to distinguish staged and unstaged changes.
- `git push -u origin main` pushes `main` and sets its upstream. After that, `git push` can use the configured upstream; `git push --dry-run` previews ref updates without sending them.

## Useful commands

- `git status` shows modified and untracked files.
- `git log` shows commit history.
- `git pull` fetches and integrates remote changes.
- `git clone` copies a remote repository locally.

## Safety habits

Add a `.gitignore` for files such as `node_modules` and `.env`, never commit passwords or API keys, check `git status` before committing, use meaningful commit messages, and avoid force-pushing unless its consequences are understood.

## References

- [Original beginner tutorial](https://dev.to/shivam4o4/git-and-github-everything-i-wish-i-knew-as-a-beginner-52pg)
- Official Git documentation: [`git init`](https://git-scm.com/docs/git-init), [`git add`](https://git-scm.com/docs/git-add), and [`git push`](https://git-scm.com/docs/git-push)

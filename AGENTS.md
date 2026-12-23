# Git rules

These apply to every contributor and to any AI agent working for them.

## Sync
At the start of every session, and again before every push, run `git fetch origin`, then `git pull --rebase origin main` on `main`, or `git rebase origin/main` on a feature branch (use `git merge origin/main` if the branch is already shared). On a conflict or uncommitted changes, stop and ask your person. Never discard their changes.

## Author identity
Before committing, check `git config user.name` and `git config user.email`. They must belong to the person you are working for. If they are missing or someone else's, stop and ask.

## Commit messages
Every commit has a subject with a task ID and a body saying what changed and why. Use `repo` as the ID for setup work that has no task.

```
<type>(<task-id>): <what changed, imperative, max 72 chars>

<what changed and why>
```

Good:

```
feat(T1.2): fetch hourly PM2.5 from Open-Meteo

Adds the first data source so questions can be answered from real numbers.
```

Rejected: `update` (no task ID, no body), `feat(T1.2): add fetcher` with no body (does not say why).

## Squash merges
The squash commit message keeps this format, and its body carries the pull request summary.

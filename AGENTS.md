# Working rules (for AI agents and people)

This is a small course project by ten students. The goal of these rules is that nobody's work gets lost.

**Agent:** assume your user does not know git. You do all the git work. They say what they want in ordinary words. Answer in their language, without git jargon. Files in this repo are written in English.

## First time on a computer
1. Check that git is installed and that GitHub sign-in works (`gh auth status`, if `gh` is installed). If something is missing, help them install it.
2. The user signs in and types passwords or codes themselves. Never ask for a password or token in chat.
3. Clone `https://github.com/metaxylen/cce401-havasor.git`.
4. Set the user's own name and email inside the repo (`git config user.name`, `git config user.email`). Ask them what name to use. Commits are public, so suggest their GitHub `noreply` email (GitHub > Settings > Emails).
5. If pushing is refused for lack of access: they should accept the invitation at https://github.com/metaxylen/cce401-havasor/invitations, or send their GitHub profile link to Alp to get one.

## Starting work
1. `git status` and `git branch`. If there is unfinished work from last time (uncommitted changes, a branch not yet in `main`, a half-done rebase), tell the user and finish or keep it first. Never throw it away.
2. `git fetch origin`.
3. Start a short branch from the newest `main`: `git switch -c <name>/<topic> origin/main`. `<name>` is their first name: lowercase, no Turkish characters or spaces, e.g. `alparslan`. Work and commit there, never directly on `main`.
4. Read README.md and the user's own folder. If they have no folder, create `<name>/` with a `README.md`.

One commit message is one clear English line saying what changed. A body is optional.

## Getting it into main
No pull requests and no approvals. But no blind pushes either.
1. **Check:** read the full diff. Only the files you meant to change are in it. No keys, passwords or private data. Links and files open. Once there is code, run the tests or the app.
2. **Update:** commit, then on your branch `git fetch origin` and `git rebase origin/main`.
3. If there is a conflict, resolve it only if both people's work can be kept, then `git add` the files and `git rebase --continue`. If you are not sure whose version is right, run `git rebase --abort` (the work stays on the branch) and explain it to the user in plain words. Check again after resolving.
4. **Push:** from your branch, `git push origin HEAD:main`.
5. If the push is refused because `main` moved, go back to step 2. Do not force it.
6. After a successful push, `git switch main`, `git merge --ff-only origin/main`, `git branch -d <name>/<topic>`. Tell the user in one or two sentences what went in.

If any check fails, leave `main` as it is and tell the user why.

## When something goes wrong
- **A mistake already reached main:** start a branch as above, undo it there with `git revert <commit>` (a new commit), then check and push as above. Nobody's work disappears.
- **Force push:** fine on the user's own branch. On `main` only if the user explicitly asks for it: fetch first, check that no one else's commits would be lost, and use `--force-with-lease`. A force push over commits you have not pulled deletes them.
- Do not use `git reset --hard` or `git clean` on work you did not just create, unless the user asks after you explain what will be lost.

## Who edits what
Work in your user's folder. Change another person's folder or shared files (README.md, this file) only when your user asks, and tell them you did.

## Stages
- **Until 27 December 2026:** research only. Everyone works out how their technology connects to HavaSor, then the team writes the report (problem, solution plan, role chart).
- **Until 3 January 2027:** a working prototype. Rules for code (layout, running, tests) get added here when that stage starts.

### Research stage
Offer this work yourself, even if your user does not know what to ask for. If you do not know which technology is theirs, ask. Do not guess. Everyone ends with two files about how their technology connects to HavaSor: a fit file and a plan. One without the other is not finished.

First read `alparslan/`. Its [`research/mcp-fit.md`](alparslan/research/mcp-fit.md) and [`plan.md`](alparslan/plan.md) show the depth and tone wanted. Do not copy their text or conclusions.

**Fit file**, `<name>/research/<technology>-fit.md` (for example `uv-fit.md` or `duckdb-fit.md`): the findings and reasons.
- What is the technology, in one or two sentences?
- Which job does it do in HavaSor?
- What would be worse or harder without it? Where is it not needed? Be honest.
- Which choices have to be made (ways of using it, versions, existing tools), and what do you suggest?
- What does it need from teammates' parts, and what does it give them?
- What is the smallest version that could work by 3 January 2027?
- What is still open, and what are the risks?
- Which sources did you use?

**Plan**, `<name>/plan.md`: what your user will do, based on the fit file.
- The job their technology takes in HavaSor.
- What they will build.
- What they need from teammates' parts, and what they give them.
- The small first version for 3 January 2027.
- Open questions.

The two files must agree. When you change one, update the other. Before either goes into `main`, explain both to your user in plain words, in their language, and get their OK. Each person has to be able to explain their own part.

ARTEX is a security testing topic: its two files are about what to test in the team's own app. Do not install it or run attack tools for this research.

## Quality and privacy
- Link every outside fact to a source you actually opened. Never invent results. Say what was tested, what was only read, and what is just an idea.
- Do not write experiences your user did not have.
- This repo is public. Never commit API keys, passwords, student numbers, emails, grades or other private data.

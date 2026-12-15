# Proposal: The weekly update commits on its own branch (the user, 2026-12-14)

## Why

`systemd/review-sweep-update.sh` runs the skill's Update section headless every Monday and
commits in the repo's working copy, on whatever branch it is on, normally `main`. Since
2026-12-14 `main` is protected on GitHub: it changes only through a pull request with CI
passing. A commit made on local `main` can no longer be pushed, and an update that lands
while you are working on another branch is mixed into that branch.

## What Changes

- The script makes a separate worktree of the repo, on a new branch
  `review-sweep-update/<YYYY-MM-DD>` started from local `main`, and runs the update there.
- Your own checkout is never touched: same branch, no file changes.
- If the update commits something, the branch is kept and the notice names it. If it commits
  nothing, the branch is removed. The worktree is removed either way.
- A test drives the script with a stand-in for `claude`, so no test calls the real tool.

## Not in this change

- Pushing the branch or opening the pull request. The script still never pushes; you do that.
- The manual update ("update the review sweep" in a session) and SKILL.md's Update steps.
- The review order, the versions table format, the timer schedule.

#!/bin/sh
# Weekly: the review-sweep skill's Update procedure, headless, in its own worktree and branch.
# Log and a desktop notice.
STATE="$HOME/.local/state/review-sweep"
LOG="$STATE/update.log"; mkdir -p "$STATE"
cd "$(dirname "$(readlink -f "$0")")/.." || exit 1

DATE=$(date +%F)
BRANCH="review-sweep-update/$DATE"
WORKTREE="$STATE/worktree-$DATE-$$"

notify() {
  if command -v notify-send >/dev/null; then
    notify-send "review-sweep update" "$1"
  fi
}

echo "== $(date -Is)" >>"$LOG"

if git show-ref --verify --quiet "refs/heads/$BRANCH"; then
  NOTICE="Branch $BRANCH already exists; stopping without changes."
  echo "$NOTICE" >>"$LOG"
  notify "$NOTICE"
  exit 0
fi

if ! git worktree add -q -b "$BRANCH" "$WORKTREE" main >>"$LOG" 2>&1; then
  NOTICE="Update failed: could not create a worktree for branch $BRANCH."
  echo "$NOTICE" >>"$LOG"
  notify "$NOTICE"
  exit 1
fi

(
  cd "$WORKTREE" || exit 1
  claude -p "/review-sweep update. Run its Update section. You are in a separate worktree for this update: edit only files in your current folder, never ~/.claude/skills or another checkout. Headless: no user to approve, so do not change the sweep's steps; only update the versions table and the changelog (note any proposal there as 'proposed, awaiting the user'), commit, and end with a 3-line summary." \
    --permission-mode acceptEdits \
    --settings '{"permissions":{"blockWritesOutsideWorkingDirectories":true}}' \
    --allowedTools "Read WebSearch WebFetch Bash(claude --version) Bash(claude plugin list) Bash(ledgerdemain review report:*) Bash(git add:*) Bash(git commit:*)"
) >>"$LOG" 2>&1
STATUS=$?

if [ "$STATUS" -ne 0 ]; then
  echo "Update failed (exit $STATUS)." >>"$LOG"
fi

HAS_COMMIT=0
if [ "$(git rev-list --count "main..$BRANCH")" -gt 0 ]; then
  HAS_COMMIT=1
fi

# The worktree goes next, so keep any edit Claude did not commit in the log.
UNCOMMITTED=$(git -C "$WORKTREE" status --porcelain 2>>"$LOG")
if [ -n "$UNCOMMITTED" ]; then
  echo "Uncommitted edits, discarded with the worktree:" >>"$LOG"
  git -C "$WORKTREE" add -A >>"$LOG" 2>&1
  git -C "$WORKTREE" diff --cached >>"$LOG" 2>&1
fi

if ! git worktree remove --force "$WORKTREE" >>"$LOG" 2>&1; then
  rm -rf "$WORKTREE"
  git worktree prune >>"$LOG" 2>&1
fi

if [ "$HAS_COMMIT" -eq 0 ]; then
  git branch -D "$BRANCH" >>"$LOG" 2>&1
fi

if [ "$HAS_COMMIT" -eq 1 ]; then
  NOTICE="Branch $BRANCH has the update. Push it and open a pull request."
elif [ "$STATUS" -ne 0 ]; then
  NOTICE="Update failed (exit $STATUS); nothing committed, branch $BRANCH removed."
elif [ -n "$UNCOMMITTED" ]; then
  NOTICE="The update committed nothing; branch $BRANCH removed."
else
  NOTICE="No changes committed; branch $BRANCH removed. Claude's summary is in $LOG."
fi
if [ -n "$UNCOMMITTED" ]; then
  NOTICE="$NOTICE It left uncommitted edits; their diff is in $LOG."
fi

echo "$NOTICE" >>"$LOG"
notify "$NOTICE"
exit "$STATUS"

# Proposal: The weekly update cannot write outside its worktree (the user, 2026-12-14)

## Why

Since RS-1 the weekly update runs `claude -p` in its own worktree, and its prompt asks it
to edit only files there. A prompt is a request, not a limit. The script passes bare `Edit`
and `Write` in `--allowedTools`, and Claude Code's permission docs say a bare tool name
pre-approves that tool outside the working directories too. The live skill in
`~/.claude/skills/review-sweep` links to the main checkout, so a run could edit the main
checkout without asking. Found in the Lane A review of PR #5 (finding 1).

## What Changes

- The script passes `--settings` with `permissions.blockWritesOutsideWorkingDirectories`
  set to `true`. Claude Code then refuses Edit, Write and NotebookEdit outside the
  working directories in every permission mode (Claude Code v2.1.314 or later).
- Bare `Edit` and `Write` leave `--allowedTools`. `--permission-mode acceptEdits` already
  approves edits inside the working directory, so nothing the update needs is lost.
- Everything else in the call stays as it is.

## Not in this change

- Shell commands. The block covers Claude's file tools only; the update's Bash rules are
  already limited to `git add`, `git commit`, `git log`, `git diff` and read-only checks.
- Sandboxing, hooks, or any change to the review order or the timer.

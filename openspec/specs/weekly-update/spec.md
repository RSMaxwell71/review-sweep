# weekly-update Specification

## Purpose

The weekly update of the review-sweep skill runs headless on a timer. This capability keeps its work on its own branch, away from `main` and from your checkout, so it reaches `main` only through a pull request.

## Requirements

### Requirement: The weekly update works on its own branch
The weekly update script SHALL run the update in a separate git worktree, on a new branch
named `review-sweep-update/<YYYY-MM-DD>` (the run's local date) started from local `main`.
It SHALL NOT commit to `main` or to the branch the repo's own checkout is on.

#### Scenario: An update with changes
- **WHEN** the update commits a change
- **THEN** that commit is on `review-sweep-update/<date>` and `main` is unchanged

#### Scenario: Your checkout is on another branch
- **WHEN** the repo's checkout is on a feature branch with uncommitted edits
- **THEN** after the run the checkout is on the same branch with the same edits, and nothing was committed to it

### Requirement: The run leaves nothing behind it does not need
The script SHALL remove its worktree when the run ends, whether the update succeeded or
failed. It SHALL keep the branch only when the branch holds at least one new commit, and
otherwise delete it. It SHALL NOT push.

The one exception: when uncommitted edits cannot be saved to the log, the script SHALL keep
the worktree and the branch, because the worktree holds the only copy.

#### Scenario: Nothing to update
- **WHEN** the update makes no commit
- **THEN** the branch and the worktree are both gone, the log says no changes, and the notice names the log

#### Scenario: Edits left uncommitted
- **WHEN** the update edits files and commits nothing
- **THEN** the branch and the worktree are both gone, the log holds the diff, and the notice says uncommitted edits were left

#### Scenario: Uncommitted edits that cannot be saved
- **WHEN** the update leaves uncommitted edits and git cannot write their diff to the log
- **THEN** the worktree and the branch are kept, and the notice names the worktree

#### Scenario: The update fails
- **WHEN** the update command exits with an error
- **THEN** the worktree is gone, the branch is kept only if it holds a commit, and the log records the failure

### Requirement: An existing branch is never overwritten
When `review-sweep-update/<date>` already exists, the script SHALL stop before running the
update, log why, and change nothing.

#### Scenario: Second run on the same day
- **WHEN** the script runs twice on one date and the first run kept its branch
- **THEN** the second run stops, logs that the branch exists, and the first branch is unchanged

### Requirement: The notice says what to do next
When a branch is kept, the desktop notice and the log SHALL name the branch and say that it
needs a push and a pull request.

#### Scenario: Branch kept
- **WHEN** the update commits a change
- **THEN** the notice names `review-sweep-update/<date>` and says to push it and open a pull request

### Requirement: Claude's file tools cannot write outside the update's worktree
The weekly update script SHALL start `claude -p` with
`permissions.blockWritesOutsideWorkingDirectories` set to `true` through `--settings`, and
SHALL NOT name `Edit` or `Write` without a path in `--allowedTools`. The setting needs
Claude Code 2.1.314 or later; the script does not check the version.

The setting covers Claude's file tools (Edit, Write, NotebookEdit), not shell commands. It
also allows writes in any folder listed in `permissions.additionalDirectories` in the user's
own Claude Code settings, which the script does not override.

#### Scenario: The flags the script passes
- **WHEN** the script starts the update
- **THEN** the `claude` call carries a `--settings` value that sets `blockWritesOutsideWorkingDirectories` to `true`, and its `--allowedTools` value has no bare `Edit` or `Write`

#### Scenario: An edit aimed at the main checkout
- **WHEN** the update tries to edit a file outside its worktree, such as the skill through `~/.claude/skills/review-sweep`
- **THEN** Claude Code refuses the edit and the main checkout is unchanged

### Requirement: The script approves no git command that can write to any path
The script SHALL NOT name `git log` or `git diff` in `--allowedTools`, because both write to
any path with `--output`. Claude Code runs their read-only forms without a rule.

#### Scenario: The git rules the script passes
- **WHEN** the script starts the update
- **THEN** its `--allowedTools` value has no `git log` or `git diff` rule

#### Scenario: A git command that writes a file
- **WHEN** the update runs `git log` or `git diff` with `--output=<path>`
- **THEN** Claude Code refuses the command and the file is unchanged

### Requirement: Edits inside the worktree still need no approval
The script SHALL keep `--permission-mode acceptEdits`, so the update can edit the versions
table and the changelog in its worktree without a prompt.

#### Scenario: The permission mode
- **WHEN** the script starts the update
- **THEN** the `claude` call carries `--permission-mode acceptEdits`

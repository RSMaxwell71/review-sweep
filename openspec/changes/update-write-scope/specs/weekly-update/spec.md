## ADDED Requirements

### Requirement: The update's Claude run cannot write outside its worktree
The weekly update script SHALL start `claude -p` with
`permissions.blockWritesOutsideWorkingDirectories` set to `true` through `--settings`, and
SHALL NOT name `Edit` or `Write` without a path in `--allowedTools`.

#### Scenario: The flags the script passes
- **WHEN** the script starts the update
- **THEN** the `claude` call carries a `--settings` value that sets `blockWritesOutsideWorkingDirectories` to `true`, and its `--allowedTools` value has no bare `Edit` or `Write`

#### Scenario: An edit aimed at the main checkout
- **WHEN** the update tries to edit a file outside its worktree, such as the skill through `~/.claude/skills/review-sweep`
- **THEN** Claude Code refuses the edit and the main checkout is unchanged

### Requirement: Edits inside the worktree still need no approval
The script SHALL keep `--permission-mode acceptEdits`, so the update can edit the versions
table and the changelog in its worktree without a prompt.

#### Scenario: The permission mode
- **WHEN** the script starts the update
- **THEN** the `claude` call carries `--permission-mode acceptEdits`

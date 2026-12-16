# review-sweep: rules for coding agents

## What this is

A Claude Code skill (`skill/`), not an app. `install.sh` symlinks `skill/` to
`~/.claude/skills/review-sweep`, and `commands/` to
`~/.claude/commands/review-sweep` (the `/review-sweep:<subcommand>` forms), so edits here are
live in every session at once.
The skill takes a branch from review to merge in eight stages; README.md explains it to users.

## Commands

```sh
./install.sh                     # link the skill + enable the weekly systemd --user timer
./install.sh --no-timer          # link the skill only
cd skill/scripts && python3 -m unittest                              # all tests
cd skill/scripts && python3 -m unittest test_where.WhereTest.<test_name> # one test
python3 skill/scripts/where.py   # stage table + Next: line, run from a project folder
```

No build, no lint, no dependencies: `where.py` is standard-library Python only; keep it so.

## Architecture

- `skill/SKILL.md` is the entry point: hard rules, the stage table, the Update procedure,
  the reviewer-versions table and the changelog. Stage details live in `skill/stages/0N-*.md`,
  read only when that stage runs. Keep SKILL.md's stage table, `where.py`'s `NEXT` map and the
  stage files in step when a stage changes.
- `skill/scripts/where.py` works out where a branch stands. It only reads git (plus
  `ledgerdemain` and `openspec` if on PATH) and writes nothing except markers
  (`where.py mark reviewed|tests`), stored in `<git-common-dir>/review-sweep/` keyed by
  commit SHA, so no state is ever committed.
- `test_where.py` builds throwaway git repos in a temp dir with a PATH holding only `git`,
  so the optional tools are always absent in tests.
- `systemd/review-sweep-update.sh` runs the SKILL.md Update section headless weekly via
  `claude -p` with a fixed tool allowlist (no bare `Edit`/`Write`, no `git log`/`git diff`:
  their `--output` writes anywhere) and `--settings` setting
  `permissions.blockWritesOutsideWorkingDirectories` to `true`, so Claude's file tools can
  edit only inside its worktree and any `additionalDirectories` in the user's settings. It
  runs in a separate git worktree on a new branch `review-sweep-update/<YYYY-MM-DD>` started
  from local `main`, never in the checkout. It may update only the versions table and the
  changelog and commit; it must never change the review order or push. The worktree is
  removed and the branch is kept only when it holds a commit. Edits left uncommitted go to
  the log; if that fails, the worktree and branch both stay. An existing branch is never
  overwritten. The `.service` file hardcodes `%h/Projects/apps/review-sweep`.
- `test_update.py` builds throwaway repos in a temp dir with fake `claude` and `notify-send`
  scripts on PATH and `HOME` in the temp dir, so no test calls the real tools or touches
  `~/.local/state`.

## Rules the skill enforces (keep them when editing)

- Never push, merge or delete a branch/worktree without asking; never push the default branch.
- Never start a paid review (Greptile, `/code-review ultra`) unless the user asks.
- `/code-review` runs at `high` unless the user asks for another level, always in the main
  session, never in a subagent.
- The five-reviewer order changes only with the user's approval; record changes as a dated
  line in the SKILL.md changelog.

## Two-lane rules

This repo uses two lanes. Lane A (Claude) writes specs, issues and reviews.
Lane B (the coding agent) implements one issue at a time.

If you are the Lane B agent:

- Work on exactly one GitHub issue, in its own branch named `issue-<number>-<short-name>`.
- Read the issue and the spec it points to. Do only what the issue asks.
- Do not change requirements, design, or anything the issue lists as out of scope.
- If the issue is unclear or conflicts with the code, stop and say so in the pull request.
  Do not guess.
- New logic that makes a choice, loops, reads input, or touches git state gets at least one test.
- Run the tests. Open a pull request that names the issue and lists any decisions you made.
- Never merge your own pull request.

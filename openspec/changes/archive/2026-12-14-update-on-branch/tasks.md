# Tasks

## 1. Weekly update on its own branch (Lane B, one issue)
- [x] 1.1 Tests first (Python unittest, next to the existing tests), one per scenario in specs/weekly-update/spec.md. Build a throwaway repo in a temp dir. Stand in for `claude` with a small fake on PATH (or a variable the script reads) that either commits a change or does nothing or exits with an error. Point HOME at the temp dir so the real log is untouched. No test may call the real `claude`, touch this repo, or touch ~/.local/state.
- [x] 1.2 Change `systemd/review-sweep-update.sh` to meet the spec. Keep it POSIX `sh`. Tell `claude -p` in its prompt to edit only files in its current folder (the worktree).
- [x] 1.3 Keep AGENTS.md's architecture note about the update script and README's "It updates itself" section in step with the new behavior.

## 2. Close (Lane A)
- [x] 2.1 Review the pull request against the spec.
- [x] 2.2 Archive this change.

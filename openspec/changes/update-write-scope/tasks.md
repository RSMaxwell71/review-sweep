# Tasks

## 1. Limit the update's writes (Lane B, one issue)
- [ ] 1.1 Tests first, in skill/scripts/test_update.py: the fake `claude` records the arguments it was given, and the tests check the two "flags" scenarios (settings value, no bare Edit or Write, acceptEdits kept). No test calls the real `claude`.
- [ ] 1.2 Change systemd/review-sweep-update.sh: add the `--settings` value, drop bare `Edit` and `Write` from `--allowedTools`, change nothing else in the call. Keep it POSIX `sh`.
- [ ] 1.3 Keep AGENTS.md's note on the update script in step.

## 2. Close (Lane A)
- [ ] 2.1 Review the pull request against the spec.
- [ ] 2.2 Check "An edit aimed at the main checkout" by hand with the real `claude`: in a throwaway worktree, with the same flags, ask it to edit a file outside; it must refuse. Record the result in the pull request.
- [ ] 2.3 Archive this change.

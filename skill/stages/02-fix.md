# Stage 2: fix

Fix the verified findings from stage 1 (or from Greptile, stage 6). Leave unverified ones
alone and say so.

```
- [ ] 1. one finding at a time: a failing test first, then the fix
- [ ] 2. commit each fix (or a small group) with a plain message
- [ ] 3. run the project's full test suite
- [ ] 4. mark tests green
- [ ] 5. ledger: set each fixed finding's verdict and fix
```

1. **Tests first** where the finding is in code that tests can reach. A comment or doc
   finding needs no test.
2. **Commit** on the branch. Never on the default branch.
3. **Full suite**: the project's own command (its CLAUDE.md or README says which). Run it
   once, after the last fix, not after every fix.
4. **Mark**: only when the whole suite passed, run
   `python3 <skill>/scripts/where.py mark tests`. A later commit makes the mark stale; that
   is the point.
5. **Ledger** (if `ledgerdemain` exists): `ledgerdemain review finding set <id> --verdict
   real-fixed --fix <sha>`; `real-deferred --fix <task>` for one left for later.

A finding that needs a design change goes to the user first. Leftovers go to the project's
task list if it has one (Backlog.md: `backlog task create`).

Next: stage 3, cleanup.

# Stage 1: review

Needs the `code-review` skill and the `pr-review-toolkit` plugin. Skip a step whose tool is
missing and say so.

Target: a commit range `BASE..HEAD` or a PR branch, in the project's own folder or worktree.
Reviews are read-only: tell every reviewer to edit nothing, commit nothing and run no full
test suite (a single test file is fine).

```
- [ ] 1. /code-review high                       (main session, alone)
- [ ] 2. pr-review-toolkit:silent-failure-hunter
- [ ] 3. pr-review-toolkit:pr-test-analyzer
- [ ] 4. pr-review-toolkit:comment-analyzer
- [ ] 5. the project's own reviewer agent         (skip if the project has none)
- [ ] 6. dedupe and verify
- [ ] 7. mark, report, and record (if a ledger is installed)
```

1. **`/code-review high`**: call the Skill tool with `code-review`, args `high BASE..HEAD`
   (another level, such as `max`, only when the user asks for it), in
   the main session. Never from a subagent: started that way its coordinator ends before its
   finders report and its verify step never runs. Wait for it to finish.
2. to 5. **The four agents**: start them in one message so they run in parallel; the order
   above is the order to list and report them in. Give each the range, the read-only rule and
   this format: a numbered list of `severity (must-fix / should-fix / nit), file:line,
   one-line summary, failure scenario`, ending `FINDINGS: <n>`. Step 5 is the project's
   reviewer agent if `.claude/agents/` defines one (for example a `<project>-reviewer`).
6. **Dedupe and verify**: merge the reports into distinct issues (most repeat). Check each
   with a failing test, a repro, or a clear reading of the code. Findings /code-review
   left unverified get the same check. Mark the rest unverified.
7. **Mark, report, record**: run `python3 <skill>/scripts/where.py mark reviewed` (it marks
   HEAD). Report distinct issues by severity, with which step found each. If the
   `ledgerdemain` command exists, record each run and finding with `ledgerdemain review`
   (its skill says how), giving `--branch` and `--commits BASE..HEAD` so `where.py` finds
   them.

Cost: step 1 is the costly one (at `max`, about $32 of notional tokens on a 15-file diff on
2026-12-12, and it helped hit the 5-hour usage limit). Warn the user before a large diff.

Not in this stage: Greptile (stage 6, paid, only when the user asks), `/code-review ultra`
(only the user can start it), and cleanup tools, which edit code (stage 3).

Next: stage 2, fix. Fixing starts only when the user asks for it.

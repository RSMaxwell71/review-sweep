# Stage 3: cleanup

Runs after the fixes, because cleanup edits code. Skip it if the `simplify` skill is
missing.

```
- [ ] 1. /simplify on the branch's changes
- [ ] 2. commit with a message that starts `cleanup:`
- [ ] 3. run the full suite; mark tests green
- [ ] 4. cheap review of the cleanup diff
```

1. **`/simplify`** alone (decision 2026-12-12). Do not use
   `pr-review-toolkit:code-simplifier`: it carries JS/React standards.
2. **Commit** with the `cleanup:` prefix. `where.py` looks for it. If /simplify changed
   nothing, make no commit and say so; the stage stays "not done" and that is fine.
3. **Tests**: full suite, then `python3 <skill>/scripts/where.py mark tests`.
4. **Cheap review** of the cleanup commit only (`<sha>^..<sha>`): `silent-failure-hunter`
   and the project's reviewer agent, in parallel, read-only. Fix what they verify (stage 2
   rules), with plain fix commits.

Next: stage 4, specs.

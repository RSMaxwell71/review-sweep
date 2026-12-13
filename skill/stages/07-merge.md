# Stage 7: merge

The merge is the user's act. Never merge, never press a merge button through a tool.

Check, then say whether the branch is ready:

```
- [ ] tests marker at HEAD (where.py: tests pass = done)
- [ ] no unverified or unfixed findings left
- [ ] specs archived, records written
- [ ] pushed, outside review settled (if one was asked for)
```

Report in a few lines: ready or not, and what is missing. If ready, give the user the one
step to merge (the PR link, or the local `git merge` command). Then stop.

Next, after the user merges: stage 8, tidy.

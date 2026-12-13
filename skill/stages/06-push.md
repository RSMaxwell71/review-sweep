# Stage 6: push and outside review

Pushing and paid reviews are the user's call.

```
- [ ] 1. ASK the user before pushing
- [ ] 2. push the branch (never the default branch)
- [ ] 3. outside review: only if the user asks
- [ ] 4. verify its findings; fix the real ones (back to stage 2)
```

1. **Ask**: say the branch, the remote and how many commits. Wait for a yes.
2. **Push**: `git push -u origin <branch>`. If the branch is the default branch, stop: say
   so and do not push. Never force-push unless the user says so.
3. **Greptile**: paid per review. Never start one unasked. If the user uses Greptile (the
   Greptile MCP tools are present), check for an existing review of the head commit first
   (`list_code_reviews` / `get_code_review`); `where.py` cannot see it. Start one review
   only when the user asks.
4. **Its findings**: treat them like stage 1 findings. Verify each, record them in the
   ledger if present (`ledgerdemain review greptile` imports them), then fix the verified
   ones by stage 2. Fixes need another push, so ask again.

Next: stage 7, merge.

# Stage 8: tidy

After the merge. Deleting is the user's call.

```
- [ ] 1. list leftovers
- [ ] 2. ASK which to delete
- [ ] 3. delete the approved ones
- [ ] 4. git worktree prune; git fetch --prune
```

1. **List**:
   - local branches merged into the default branch: `git branch --merged <default>`;
   - worktrees on those branches: `git worktree list`;
   - remote branches already merged: `git branch -r --merged origin/<default>`.
   A squash or rebase merge does not show as merged; check those by hand (the PR state).
2. **Ask**: show the list and wait. A worktree with uncommitted files is never deleted
   without saying so first.
3. **Delete** only what the user approved: `git worktree remove <path>`, `git branch -d
   <name>` (not `-D`), `git push origin --delete <name>` for remote ones the user named.
4. **Prune**: `git worktree prune` and `git fetch --prune`.

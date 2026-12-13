# Stage 5: record

Write down what the branch did, in the places the project already keeps. Skip each place
the project does not use.

```
- [ ] 1. task list: tasks this branch finished → Done
- [ ] 2. decision log: one line per decision made on this branch
- [ ] 3. ledger: every run recorded, every finding has a verdict
- [ ] 4. commit
```

1. **Backlog.md** (a `backlog/` folder and the `backlog` command): `backlog task edit <id>
   -s Done` for each task this branch finished. Other task lists: the project's own way.
2. **Decision log**: if the project keeps one (its CLAUDE.md says where), append a line for
   each decision made on the branch, in the log's own format and numbering.
3. **Ledger** (`ledgerdemain`): `ledgerdemain review run list` and `finding list`; record any
   missing run and set every `unverified` verdict you can.
4. **Commit** the task and log changes.

Run `where.py` again. Next: stage 6, push.

# Stage 4: specs

Only if the project uses OpenSpec (an `openspec/` folder and the `openspec` command).
Otherwise skip.

```
- [ ] 1. list changes built on this branch
- [ ] 2. verify each one
- [ ] 3. archive each one
- [ ] 4. openspec validate --all
- [ ] 5. repoint citations that moved
- [ ] 6. commit
```

1. **List**: `openspec list`. A change is built when all its tasks are ticked.
2. **Verify**: the `openspec-verify-change` skill, once per built change. Fix what it finds
   (stage 2 rules) before archiving.
3. **Archive**: `openspec archive <name> --yes`. Use `--skip-specs` only when the main specs
   already hold every requirement of the change's delta specs word for word. Check that
   first, by reading both. Never use `--no-validate`. If archive refuses a requirement with
   no `#### Scenario:`, add one.
4. **Validate**: `openspec validate --all` must pass.
5. **Citations**: archiving moves `openspec/changes/<name>/` to
   `openspec/changes/archive/<date>-<name>/`. Grep the files this branch edited for the old
   path and repoint each one.
6. **Commit** the archive and the repointed citations together.

Next: stage 5, record.

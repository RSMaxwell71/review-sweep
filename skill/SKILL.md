---
name: review-sweep
description: Takes a branch or PR from review to merge in eight stages - a full code-review sweep in a fixed order (/code-review max, then silent-failure-hunter, pr-test-analyzer, comment-analyzer and the project's own reviewer agent), then fix, cleanup, OpenSpec archive, records, push and outside review, merge, tidy. With no arguments it works out where the branch stands and names the next step. Also updates itself by checking the third-party reviewers for new versions. Use when the user asks for a full, thorough or comprehensive review, a review sweep, a pre-merge review of a PR, what is left before a merge, to take a PR through to merge, to clean up after a merge, or to update the review sweep.
---

# Review sweep

Needs Claude Code, the `code-review` skill and the `pr-review-toolkit` plugin. Every other
tool is optional; a stage whose tool is missing skips itself. `<skill>` below is this
skill's folder (normally `~/.claude/skills/review-sweep`).

## Hard rules

- Never push, merge or delete a branch or worktree without asking the user first.
- Never push the default branch. The merge is always the user's act.
- Never start a paid review (Greptile, `/code-review ultra`) unless the user asks.
- `/code-review max` runs in the main session, never from a subagent.

## Where am I

`/review-sweep` with no arguments: from the project folder run

```sh
python3 <skill>/scripts/where.py            # add --branch <name> or --base <ref> if needed
```

Show the user its table and its `Next:` line, then offer that stage. It reads git, the
ledger (`ledgerdemain`) and `openspec`; it writes nothing. "unknown" means the script cannot
see it: outside review needs the Greptile MCP (stage 6 says how).

`/review-sweep <stage>` jumps to that stage. `/review-sweep update` runs the Update section.

## Stages

Read a stage's file only when you run that stage.

| # | Stage | File | Done when |
|---|---|---|---|
| 1 | review | [stages/01-review.md](stages/01-review.md) | review marker; findings verified |
| 2 | fix | [stages/02-fix.md](stages/02-fix.md) | real findings fixed; tests marker at HEAD |
| 3 | cleanup | [stages/03-cleanup.md](stages/03-cleanup.md) | a `cleanup:` commit after the review |
| 4 | specs | [stages/04-specs.md](stages/04-specs.md) | no built OpenSpec change left unarchived |
| 5 | record | [stages/05-record.md](stages/05-record.md) | tasks Done, decisions logged, ledger complete |
| 6 | push | [stages/06-push.md](stages/06-push.md) | pushed (asked first); outside review settled |
| 7 | merge | [stages/07-merge.md](stages/07-merge.md) | the user merged |
| 8 | tidy | [stages/08-tidy.md](stages/08-tidy.md) | no merged branches or worktrees left (asked first) |

The skill writes two markers with `where.py mark reviewed|tests` (stage 1, after a review;
stages 2 and 3, after a green full suite). They live in the git dir, keyed by commit, so
nothing is committed. Fixing starts only when the user asks; after that, go stage by stage
and run `where.py` again between stages.

## Why these five reviewers

From 17 reviews of one 6-commit range (2026-12-12, 25 problems): every other tool's finds
were all found by one of these too. Dropped: /code-review low, medium, high, xhigh;
pr-review-toolkit code-reviewer (Opus, Sonnet, Haiku) and type-design-analyzer;
multipass-code-review; ponytail-review; security-review; the project reviewer at low effort.
One sample: the update below revisits it.

## Update

Run when the user asks to update the review sweep, or on its schedule.

1. **Versions**: `claude --version` and `claude plugin list`. Compare with the table below.
2. **Changes**: for each tool whose version changed, read its changelog or README (the
   plugin's folder, or its repository) and note what changed for reviewing: new agents or
   skills, removed ones, model or level changes. For Greptile, read its docs and changelog
   on the web for tier, price and review-feature changes.
3. **Evidence**: if `ledgerdemain` is installed, run `ledgerdemain review report --since
   <last update date>`. Propose a change to the five only when at least two sweeps show it:
   a dropped tool finding what none of the five found, or one of the five fully overlapped.
4. **Write it down here**: update the versions table, add a dated line to the changelog,
   and change the review steps (`stages/01-review.md`) only for a proposal the user
   approves. Commit the skill's repository if it is one; never push.
5. Tell the user what changed, in a few lines.

### Versions

| Tool | Version | Checked |
|---|---|---|
| Claude Code (`/code-review`) | 2.1.346 | 2026-12-12 |
| pr-review-toolkit | 1.0.1 | 2026-12-12 |
| greptile plugin | 1.3.1 | 2026-12-12 |
| multipass-code-review | synced, no version | 2026-12-12 |

### Changelog

- 2026-12-12: first version. Order set by the user: /code-review max, silent-failure-hunter,
  pr-test-analyzer, comment-analyzer, the project's reviewer agent.
- 2026-12-12: v2. Stage awareness: `/review-sweep` with no args runs `scripts/where.py` and
  names the next step. The whole-PR pipeline in eight stages (review, fix, cleanup, specs,
  record, push, merge, tidy), one reference file each. Cleanup is `/simplify` alone;
  `pr-review-toolkit:code-simplifier` is not used (it carries JS/React standards).
- 2026-12-12: cleanup's check of the /simplify diff uses ponytail-review (silent-failure-hunter
  when ponytail is missing), at the user's word.

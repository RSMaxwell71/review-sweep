---
name: review-sweep
description: Takes a branch or PR from review to merge in eight stages - a full code-review sweep in a fixed order (/code-review high, then silent-failure-hunter, pr-test-analyzer, comment-analyzer and the project's own reviewer agent), then fix, cleanup, OpenSpec archive, records, push and outside review, merge, tidy. With no arguments it works out where the branch stands and names the next step. Also updates itself by checking the third-party reviewers for new versions. Use when the user asks for a full, thorough or comprehensive review, a review sweep, a pre-merge review of a PR, what is left before a merge, to take a PR through to merge, to clean up after a merge, or to update the review sweep.
---

# Review sweep

Needs Claude Code, the `code-review` skill and the `pr-review-toolkit` plugin. Every other
tool is optional; a stage whose tool is missing skips itself. `<skill>` below is this
skill's folder (normally `~/.claude/skills/review-sweep`).

## Hard rules

- Never push, merge or delete a branch or worktree without asking the user first.
- Never push the default branch. The merge is always the user's act.
- Never start a paid review (Greptile, `/code-review ultra`) unless the user asks.
- `/code-review` runs at `high` unless the user asks for another level, always in the main
  session, never from a subagent.

## Where am I

Every `/review-sweep` call, with or without a subcommand (except `update` and `help`),
starts here: from the project folder run

```sh
python3 <skill>/scripts/where.py            # add --branch <name> or --base <ref> if needed
```

Show the user its table (first column: stage number and name) and its `Next:` line (it names the stage, e.g. "stage 2 of 8, fix").
It reads git, the ledger (`ledgerdemain`) and `openspec`; it writes nothing. "unknown" means
the script cannot see it: outside review needs the Greptile MCP (stage 6 says how).

## Subcommands

| Command | Does |
|---|---|
| `/review-sweep` | where am I, then offer the `Next:` stage |
| `/review-sweep review` … `tidy` | where am I, then run that stage (any of the eight names below); if it is not the `Next:` stage, say so in one line and go on |
| `/review-sweep next` | where am I, then run the `Next:` stage |
| `/review-sweep update` | the Update section |
| `/review-sweep help` | print this table and the stage table; run nothing |

Each subcommand also has its own command, `/review-sweep:<subcommand>` (e.g. `/review-sweep:fix`),
from the repo's `commands/`; it calls this skill with that subcommand.

Anything else: print this table and stop.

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
| Claude Code (`/code-review`) | 2.1.346 | 2026-12-14 |
| pr-review-toolkit | 1.0.1 | 2026-12-14 |
| greptile plugin | 1.3.1 | 2026-12-14 |
| multipass-code-review | synced, no version | 2026-12-14 |

### Changelog

- 2026-12-12: first version. Order set by the user: /code-review max, silent-failure-hunter,
  pr-test-analyzer, comment-analyzer, the project's reviewer agent.
- 2026-12-12: v2. Stage awareness: `/review-sweep` with no args runs `scripts/where.py` and
  names the next step. The whole-PR pipeline in eight stages (review, fix, cleanup, specs,
  record, push, merge, tidy), one reference file each. Cleanup is `/simplify` alone;
  `pr-review-toolkit:code-simplifier` is not used (it carries JS/React standards).
- 2026-12-12: cleanup's check of the /simplify diff uses ponytail-review (silent-failure-hunter
  when ponytail is missing), at the user's word.
- 2026-12-12: subcommands (`next`, `help`, the eight stage names, `update`) listed in SKILL.md;
  every stage call shows where.py's table first, and its `Next:` line names the stage number.
- 2026-12-12: where.py's table leads with each row's stage number and name; `/review-sweep:<subcommand>`
  commands (`commands/`, linked by install.sh).
- 2026-12-14: update. No version changes; no newer Greptile changelog or price entry found.
  Ledger since 2026-12-12 (119 runs): two dropped tools kept finding issues no other reviewer
  found: type-design-analyzer (14 runs, 55 unique) and pr-review-toolkit:code-reviewer on Opus
  (17 runs, 30 unique). Proposed, awaiting the user: add one or both to the five. The report
  counts "unique" across all reviewers on a range, not per sweep against the five; check first.
- 2026-12-15: /code-review defaults to `high`, not `max`, at the user's word; `max` only when asked.
